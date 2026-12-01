"""controleer_tekening.py - controleert een werktekening van de as volgens de tekenregels (Skill 'as-tekening').

Zelfstandig script: alleen Python, leest tekening.svg en ontwerp.json uit één map.

  python controleer_tekening.py <ontwerpmap>          rapport; exitcode 0 = goed, 1 = afgekeurd
  python controleer_tekening.py --hook                als hook in Claude Code (PostToolUse): leest de JSON van de
                                                      hook op stdin; exitcode 2 + melding = de agent moet herstellen

Regels (zie references/tekenregels.md):
  T1 titelblok: titel, tekeningnummer en materiaal ingevuld
  T2 stempel: CONCEPT (of een vrijgavetekst), zolang een mens de tekening niet heeft vrijgegeven
  T3 elke diameter en elke segmentlengte uit het ontwerp staat als maat op de tekening
  T4 alles ligt binnen het tekenkader (20..410 x 10..287 mm op A3)
"""
import html
import json
import re
import sys
from pathlib import Path

KADER = (20, 410, 10, 287)


def _nl(x):
    return f"{x:g}".replace(".", ",")


def teksten(svg):
    return [html.unescape(t) for t in re.findall(r"<text[^>]*>(.*?)</text>", svg, re.S)]


def coordinaten(svg):
    """Alle x- en y-waarden van lijnen, teksten, rechthoeken, cirkels en polylijnen (in mm op het blad)."""
    xs, ys = [], []
    svg = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)        # pijlpunten en arcering zijn geen tekening
    for k, v in re.findall(r'\b(x|x1|x2|cx|y|y1|y2|cy)="(-?[\d.]+)"', svg):
        (xs if k.startswith(("x", "cx")) else ys).append(float(v))
    for pts in re.findall(r'points="([^"]+)"', svg):
        for paar in pts.split():
            x, y = paar.split(",")
            xs.append(float(x))
            ys.append(float(y))
    return xs, ys


def regel_titelblok(svg, ontwerp):
    t = " | ".join(teksten(svg))
    fout = []
    if re.search(r"Tekeningnr\.\s*(\||$)", t):
        fout.append("tekeningnummer ontbreekt")
    if re.search(r"Materiaal:\s*(\||$)", t):
        fout.append("materiaal ontbreekt")
    return fout


def regel_stempel(svg, ontwerp):
    t = " ".join(teksten(svg))
    return [] if ("CONCEPT" in t or "VRIJGEGEVEN" in t) else ["stempel CONCEPT ontbreekt"]


def regel_maten(svg, ontwerp):
    t = set(teksten(svg))
    fout = []
    for i, s in enumerate(ontwerp["segmenten"]):
        if f"Ø{_nl(s['diameter_mm'])}" not in t:
            fout.append(f"segment {i} ({s.get('naam', '')}): diametermaat Ø{_nl(s['diameter_mm'])} ontbreekt")
        if _nl(s["lengte_mm"]) not in t:
            fout.append(f"segment {i} ({s.get('naam', '')}): lengtemaat {_nl(s['lengte_mm'])} ontbreekt")
    return fout


def regel_kader(svg, ontwerp):
    xs, ys = coordinaten(svg)
    x0, x1, y0, y1 = KADER
    buiten_x = [x for x in xs if x < x0 - 0.01 or x > x1 + 0.01]
    buiten_y = [y for y in ys if y < y0 - 0.01 or y > y1 + 0.01]
    if buiten_x or buiten_y:
        return [f"{len(buiten_x) + len(buiten_y)} coördinaten buiten het tekenkader (kies een kleinere schaal)"]
    return []


REGELS = [("T1", "titelblok ingevuld", regel_titelblok), ("T2", "stempel CONCEPT", regel_stempel),
          ("T3", "alle diameters en lengtes bemaat", regel_maten), ("T4", "binnen het tekenkader", regel_kader)]


def controleer(map_):
    map_ = Path(map_)
    svg = (map_ / "tekening.svg").read_text(encoding="utf-8")
    ontwerp = json.loads((map_ / "ontwerp.json").read_text(encoding="utf-8"))
    uit = []
    for rid, naam, f in REGELS:
        fouten = f(svg, ontwerp)
        uit.append({"regel": rid, "naam": naam, "ok": not fouten, "fouten": fouten})
    return uit


def samenvatting(rapport):
    return "; ".join(f"{r['regel']}: {', '.join(r['fouten'])}" for r in rapport if not r["ok"])


def hook():
    """Claude Code PostToolUse-hook: alleen ingrijpen als er een tekening.svg is geschreven."""
    try:
        d = json.load(sys.stdin)
    except ValueError:
        return 0
    pad = (d.get("tool_input") or {}).get("file_path", "")
    if not pad.endswith("tekening.svg"):
        return 0
    rapport = controleer(Path(pad).parent)
    if all(r["ok"] for r in rapport):
        return 0
    print("Tekening afgekeurd door de tekencontrole: " + samenvatting(rapport) + ". Herstel de tekening.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    if "--hook" in sys.argv:
        sys.exit(hook())
    rapport = controleer(sys.argv[1] if len(sys.argv) > 1 else ".")
    for r in rapport:
        print(("  OK    " if r["ok"] else "  FOUT  ") + f"{r['regel']} {r['naam']}" + ("" if r["ok"] else ": " + "; ".join(r["fouten"])))
    sys.exit(0 if all(r["ok"] for r in rapport) else 1)
