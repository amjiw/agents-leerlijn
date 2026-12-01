"""vergelijk.py - UITWERKING van stap O2 (vergelijk met je eigen mijn_vergelijk.py).

  python uitwerking/vergelijk.py                                   nep en nep-gokker (gratis)
  python uitwerking/vergelijk.py --modellen nep claudecode         met een echt model erbij
  python uitwerking/vergelijk.py --modellen anthropic:claude-opus-5-5 anthropic:claude-haiku-5-5 --runs 3

Gemeten per model: hoeveel antwoorden GELDIG zijn (bruikbare JSON die een as beschrijft), hoeveel GOED zijn (precies
de as uit de omschrijving), tokens en tijd. De referentie komt uit ontwerpvragen.json, niet uit een model.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
STAP = HIER.parent if HIER.name == "uitwerking" else HIER
spec = importlib.util.spec_from_file_location("agent_o2", STAP / "agent.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
M = A.model
import asmodel as AM  # noqa: E402  (agent.py zette kern/ al op het pad)


def lees_json(antwoord):
    """Haal de JSON uit het antwoord van het model. Modellen zetten er soms tekst of ```json omheen.
    Geeft een dict terug, of None als er geen geldige JSON in staat."""
    m = re.search(r"\{.*\}", antwoord or "", re.S)
    if not m:
        return None
    try:
        p = json.loads(m.group(0))
    except ValueError:
        return None
    return p if isinstance(p, dict) else None


def fouten_in(p):
    """Lijst met fouten; leeg = bruikbaar voor het CAD-programma."""
    if p is None:
        return ["geen JSON gevonden"]
    f = AM.fouten(p)
    for i, s in enumerate(p.get("segmenten") or []):
        if not isinstance(s, dict) or not isinstance(s.get("naam"), str) or not s["naam"].strip():
            f.append(f"segment {i}: naam ontbreekt")
    return f


def goed(p, verwacht):
    """Precies de as uit de omschrijving? Zelfde segmenten (naam zonder hoofdlettergevoeligheid, lengte, diameter) in
    dezelfde volgorde, dezelfde spiebanen en dezelfde afschuining. Getallen mogen 0,01 mm verschillen."""
    if p is None:
        return False
    gelijk = lambda a, b: isinstance(a, (int, float)) and abs(a - b) <= 0.01
    s1, s2 = p["segmenten"], verwacht["segmenten"]
    if len(s1) != len(s2):
        return False
    for a, b in zip(s1, s2):
        if a["naam"].strip().lower() != b["naam"].lower() or not gelijk(a["lengte_mm"], b["lengte_mm"]) \
                or not gelijk(a["diameter_mm"], b["diameter_mm"]):
            return False
    k1 = sorted(p.get("spiebanen", []), key=lambda k: k.get("segment", -1))
    k2 = sorted(verwacht["spiebanen"], key=lambda k: k["segment"])
    if len(k1) != len(k2):
        return False
    for a, b in zip(k1, k2):
        if a.get("segment") != b["segment"] or not all(gelijk(a.get(x), b[x]) for x in ("breedte_mm", "diepte_mm", "lengte_mm")):
            return False
    return gelijk(p.get("afschuining_mm", 1.0), verwacht["afschuining_mm"])


def toets(model_naam, vragen, runs=1):
    for k in M.GEBRUIK:
        M.GEBRUIK[k] = 0
    rijen = []
    for v in vragen:
        for _ in range(runs):
            try:
                antwoord = A.parameterset(v["vraag"], model_naam)
            except Exception as e:  # noqa: BLE001  - een kapot antwoord telt als fout, de toets gaat door
                antwoord = f"FOUT: {e}"
            p = lees_json(antwoord)
            f = fouten_in(p)
            rijen.append({"id": v["id"], "geldig": not f, "goed": not f and goed(p, v["verwacht"]), "fouten": f})
    n = len(rijen)
    return {"model": model_naam, "geldig": sum(r["geldig"] for r in rijen) / n, "goed": sum(r["goed"] for r in rijen) / n,
            "tokens": M.GEBRUIK["tokens_in"] + M.GEBRUIK["tokens_uit"], "seconden": round(M.GEBRUIK["seconden"], 1),
            "fout": [r["id"] for r in rijen if not r["goed"]]}


if __name__ == "__main__":
    modellen = sys.argv[sys.argv.index("--modellen") + 1:] if "--modellen" in sys.argv else ["nep", "nep-gokker"]
    modellen = [m for m in modellen if not m.startswith("--")]
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 1
    if "--runs" in sys.argv:
        modellen = [m for m in modellen if m != str(runs)]
    vragen = json.loads((STAP / "ontwerpvragen.json").read_text(encoding="utf-8"))
    print(f"{'model':32} {'geldig':>7} {'goed':>6} {'tokens':>8} {'sec':>6}  fout bij")
    for m in modellen:
        r = toets(m, vragen, runs)
        print(f"{m:32} {r['geldig']:>7.0%} {r['goed']:>6.0%} {r['tokens']:>8} {r['seconden']:>6}  {', '.join(r['fout']) or '-'}")
