"""asmodel.py - de getrapte as als parameters, met massa, doorsneden, een 3D-net en STL-export.

Werkt met alleen Python (geen extra pakketten). Het 3D-net ontstaat door de halve contour rond de x-as te wentelen,
zoals een constructeur een as modelleert. Met CadQuery (optioneel) maakt step() er een echt CAD-model (STEP) van.

Parameters (een dict, zoals een agent ze als JSON geeft):
  {"segmenten": [{"naam": "lagerzitting A", "lengte_mm": 25, "diameter_mm": 30}, ...],      van links naar rechts
   "spiebanen": [{"segment": 2, "breedte_mm": 10, "diepte_mm": 5, "lengte_mm": 36}, ...],   midden in het segment, boven
   "afschuining_mm": 1.0}                                                                  aan beide uiteinden, 45 graden
"""
import json
import math
from pathlib import Path

HIER = Path(__file__).resolve().parent


def ontwerpmap():
    """De map met het eigen ontwerp: omgevingsvariabele ONTWERPMAP, anders ontwerpen/mijn_ontwerp."""
    import os
    return Path(os.environ.get("ONTWERPMAP") or HIER.parent / "mijn_ontwerp")


def opdracht(origineel=False):
    """De opdracht. Is er in de ontwerpmap een opdracht_actueel.json (na een wijzigingsverzoek, stap O5), dan die."""
    actueel = ontwerpmap() / "opdracht_actueel.json"
    f = actueel if actueel.exists() and not origineel else HIER / "opdracht.json"
    return json.loads(f.read_text(encoding="utf-8"))


def materialen():
    return json.loads((HIER.parents[1] / "materiaal" / "materialen.json").read_text(encoding="utf-8"))


def standaard_as(opd=None):
    """De as die precies uit de componenten van de opdracht volgt (het voorbeeldontwerp)."""
    opd = opd or opdracht()
    diam = {"schouder": 38, "tussenstuk": 34}     # tussenstuk: 2 mm schouder voor lager B (E6)
    seg, spie = [], []
    for i, c in enumerate(opd["componenten"]):
        seg.append({"naam": c["naam"], "lengte_mm": c["lengte_mm"], "diameter_mm": c.get("boring_mm", diam.get(c["soort"]))})
        if "spie" in c:
            spie.append({"segment": i, **c["spie"]})
    return {"segmenten": seg, "spiebanen": spie, "afschuining_mm": 1.0}


# ------------------------------------------------------------------ controle van de invoer
def fouten(p):
    """Lijst met foutmeldingen (leeg = de parameters beschrijven een geldige as). Geschreven voor een lezer die
    alleen deze tekst ziet, bijvoorbeeld een taalmodel dat zijn invoer moet verbeteren."""
    if not isinstance(p, dict) or not isinstance(p.get("segmenten"), list) or not p["segmenten"]:
        return ["'segmenten' ontbreekt of is leeg: geef een lijst {naam, lengte_mm, diameter_mm} van links naar rechts"]
    uit = []
    for i, s in enumerate(p["segmenten"]):
        for k in ("lengte_mm", "diameter_mm"):
            if not isinstance(s.get(k), (int, float)) or isinstance(s.get(k), bool) or s[k] <= 0:
                uit.append(f"segment {i}: '{k}' moet een positief getal zijn (kreeg {s.get(k)!r})")
    if uit:
        return uit
    c = p.get("afschuining_mm", 1.0)
    d_eind = min(p["segmenten"][0]["diameter_mm"], p["segmenten"][-1]["diameter_mm"])
    if not isinstance(c, (int, float)) or not 0 <= c < d_eind / 4:
        uit.append(f"afschuining_mm ({c!r}) moet tussen 0 en een kwart van de einddiameter ({d_eind / 4:g}) liggen")
    for j, k in enumerate(p.get("spiebanen", [])):
        if not isinstance(k.get("segment"), int) or not 0 <= k["segment"] < len(p["segmenten"]):
            uit.append(f"spiebaan {j}: 'segment' moet een segmentnummer 0..{len(p['segmenten']) - 1} zijn (kreeg {k.get('segment')!r})")
            continue
        if not all(isinstance(k.get(x), (int, float)) and k[x] > 0 for x in ("breedte_mm", "diepte_mm", "lengte_mm")):
            uit.append(f"spiebaan {j}: breedte_mm, diepte_mm en lengte_mm moeten positieve getallen zijn")
            continue
        s = p["segmenten"][k["segment"]]
        if k["lengte_mm"] > s["lengte_mm"] - 2:
            uit.append(f"spiebaan {j} ({k['lengte_mm']:g} mm) past niet in segment {k['segment']} ({s['lengte_mm']:g} mm): laat 1 mm aan elke kant")
        if k["lengte_mm"] <= k["breedte_mm"]:
            uit.append(f"spiebaan {j}: lengte_mm moet groter zijn dan breedte_mm")
        if k["diepte_mm"] >= s["diameter_mm"] / 4:
            uit.append(f"spiebaan {j}: diepte_mm ({k['diepte_mm']:g}) moet kleiner zijn dan een kwart van de diameter ({s['diameter_mm'] / 4:g})")
    return uit


# ------------------------------------------------------------------ geometrie
def grenzen(p):
    g, x = [], 0.0
    for s in p["segmenten"]:
        g.append((x, x + s["lengte_mm"]))
        x += s["lengte_mm"]
    return g


def lengte(p):
    return sum(s["lengte_mm"] for s in p["segmenten"])


def contour(p):
    """De halve contour (x, r) van links-onder (0, 0) tot rechts-onder (L, 0), met afschuiningen en schouders."""
    seg, c = p["segmenten"], p.get("afschuining_mm", 1.0)
    L = lengte(p)
    r0, rn = seg[0]["diameter_mm"] / 2, seg[-1]["diameter_mm"] / 2
    pts = [(0.0, 0.0), (0.0, r0 - c)] + ([(c, r0)] if c > 0 else [])
    for (x0, x1), s, volg in zip(grenzen(p), seg, seg[1:] + [None]):
        r = s["diameter_mm"] / 2
        if volg is not None and volg["diameter_mm"] != s["diameter_mm"]:
            pts += [(x1, r), (x1, volg["diameter_mm"] / 2)]
    pts += ([(L - c, rn)] if c > 0 else []) + [(L, rn - c), (L, 0.0)]
    schoon = [pts[0]]
    for q in pts[1:]:
        if q != schoon[-1]:
            schoon.append(q)
    return schoon


NORMSTRALEN = (0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.5, 3.0)


def afrondingen(p):
    """De afronding (holle straal) in elke schouder, en of de gewenste straal daar past.

    Gewenst is p["afronding_mm"] (standaard 1 mm). Per schouder wordt de grootste normstraal gekozen die
    - hoogstens de halve schouderhoogte is, zodat er een vlak aanlegvlak overblijft (lager, naaf);
    - minstens 1 mm vrij blijft van een spiebaan in het dunne segment.
    Let op: aan een lagerzitting moet de straal ook kleiner zijn dan de afronding van het lager (r_s in de catalogus)."""
    seg, g = p["segmenten"], grenzen(p)
    R0 = p.get("afronding_mm", 1.0)
    uit = []
    for i in range(len(seg) - 1):
        d1, d2 = seg[i]["diameter_mm"], seg[i + 1]["diameter_mm"]
        if d1 == d2:
            continue
        x = g[i][1]
        klein = i if d1 < d2 else i + 1
        h = abs(d1 - d2) / 2
        ruimte = seg[klein]["lengte_mm"]
        for k in p.get("spiebanen", []):
            if k["segment"] == klein:
                ruimte = min(ruimte, (seg[klein]["lengte_mm"] - k["lengte_mm"]) / 2)
        grens = min(R0, h / 2, ruimte - 1)
        R = max([r for r in NORMSTRALEN if r <= grens + 1e-9], default=0)
        reden = ("past" if R >= R0 else
                 f"verkleind: schouder {h:g} mm hoog, hoogstens de helft".replace(".", ",") if h / 2 < R0 else
                 "verkleind: te dicht bij de spiebaan")
        if R == 0:            # lage overgang (bijvoorbeeld een montagestap): dan toch een kleine afronding, hoogstens h
            R = max([r for r in NORMSTRALEN if r <= min(R0, h, ruimte - 1) + 1e-9], default=0)
            reden = (f"kleine afronding: overgang maar {h:g} mm hoog (geen aanlegvlak)".replace(".", ",") if R else
                     f"geen afronding mogelijk: overgang {h:g} mm hoog".replace(".", ",") if h < NORMSTRALEN[0] else
                     "geen afronding mogelijk: spiebaan te dicht bij de overgang")
        uit.append({"x": x, "segment_klein": klein, "kant": "links" if klein == i else "rechts",
                    "r_klein": seg[klein]["diameter_mm"] / 2, "h": h, "R_gewenst": R0, "R": R, "reden": reden})
    return uit


def spievolume(k):
    return k["breedte_mm"] * k["diepte_mm"] * (k["lengte_mm"] - k["breedte_mm"]) + math.pi * k["breedte_mm"] ** 2 / 4 * k["diepte_mm"]


def massa(p, dichtheid_kg_m3=7850):
    """Volume en massa: de contour als afgeknotte kegels, min de spiebanen."""
    pts = contour(p)
    V = sum(math.pi / 3 * (x2 - x1) * (r1 * r1 + r1 * r2 + r2 * r2) for (x1, r1), (x2, r2) in zip(pts, pts[1:]) if x2 > x1)
    V -= sum(spievolume(k) for k in p.get("spiebanen", []))
    return {"volume_cm3": round(V / 1000, 2), "massa_kg": round(V * 1e-9 * dichtheid_kg_m3, 3), "lengte_mm": round(lengte(p), 2)}


def segment_op(p, x_mm):
    for i, (x0, x1) in enumerate(grenzen(p)):
        if x0 <= x_mm <= x1:
            return i
    return None


def doorsnede(p, x_mm):
    """Diameter, oppervlak en weerstandsmomenten op plaats x (met spiebaan als die daar ligt; benadering DIN 6885)."""
    i = segment_op(p, x_mm)
    if i is None:
        return {"fout": f"x_mm = {x_mm} ligt buiten de as (0 .. {lengte(p):g} mm)"}
    d = p["segmenten"][i]["diameter_mm"]
    A, Wb, Wt = math.pi * d ** 2 / 4, math.pi * d ** 3 / 32, math.pi * d ** 3 / 16
    x0, x1 = grenzen(p)[i]
    spie = None
    for k in p.get("spiebanen", []):
        xm = (x0 + x1) / 2
        if k["segment"] == i and abs(x_mm - xm) <= k["lengte_mm"] / 2:
            spie = k
            b, t = k["breedte_mm"], k["diepte_mm"]
            A -= b * t
            Wb -= b * t * (d - t) ** 2 / (2 * d)
            Wt -= b * t * (d - t) ** 2 / (2 * d)
    return {"x_mm": x_mm, "segment": i, "naam": p["segmenten"][i].get("naam", f"segment {i}"), "diameter_mm": d,
            "A_mm2": round(A, 1), "W_b_mm3": round(Wb, 1), "W_t_mm3": round(Wt, 1), "spiebaan": spie is not None}


def lagerposities(p):
    """Hart van de segmenten met 'lager' in de naam, en van het kettingwiel (None als het er niet is)."""
    g = grenzen(p)
    hart = lambda i: (g[i][0] + g[i][1]) / 2
    lagers = [hart(i) for i, s in enumerate(p["segmenten"]) if "lager" in s.get("naam", "").lower()]
    kw = [hart(i) for i, s in enumerate(p["segmenten"]) if "kettingwiel" in s.get("naam", "").lower()]
    return {"lagers_x_mm": lagers, "kettingwiel_x_mm": kw[0] if kw else None}


# ------------------------------------------------------------------ 3D-net (voor de viewer en STL)
def net(p, n=64, kleuren=None):
    """Driehoeksnet: elke rand van de contour wordt een ring van vlakjes. Kleur per segment (RGB 0..1).
    Geeft {"positions", "indices", "colors"} (platte lijsten, zoals three.js ze wil) plus "spie" voor de spiebanen."""
    kleuren = kleuren or {}
    pos, idx, col = [], [], []
    g = grenzen(p)
    pts = contour(p)
    for (x1, r1), (x2, r2) in zip(pts, pts[1:]):
        i = segment_op(p, (x1 + x2) / 2 if x2 != x1 else x1) or 0
        kl = kleuren.get(i, (0.70, 0.74, 0.78))
        start = len(pos) // 3
        for x, r in ((x1, r1), (x2, r2)):
            for j in range(n):
                t = 2 * math.pi * j / n
                pos += [round(x, 3), round(r * math.cos(t), 3), round(r * math.sin(t), 3)]
                col += list(kl)
        for j in range(n):
            a, b = start + j, start + (j + 1) % n
            c, d = a + n, b + n
            idx += [a, c, b, b, c, d]
    spie = []
    for k in p.get("spiebanen", []):                       # spiebaan als donker vlak bovenop (y = r), voor het beeld
        x0, x1 = g[k["segment"]]
        xm, r = (x0 + x1) / 2, p["segmenten"][k["segment"]]["diameter_mm"] / 2
        h, half = k["breedte_mm"] / 2, k["lengte_mm"] / 2 - k["breedte_mm"] / 2
        omtrek = []
        for j in range(17):
            t = -math.pi / 2 + math.pi * j / 16
            omtrek.append((xm + half + h * math.cos(t), h * math.sin(t)))
        for j in range(17):
            t = math.pi / 2 + math.pi * j / 16
            omtrek.append((xm - half + h * math.cos(t), h * math.sin(t)))
        y = r + 0.05
        spie.append([[round(x, 3), round(y, 3), round(z, 3)] for x, z in omtrek])
    return {"positions": pos, "indices": idx, "colors": [round(c, 3) for c in col], "spie": spie}


def straal_op(nt, x_mm):
    """MEET de straal van het net op plaats x: snijd elke ringrand met het vlak x en neem de grootste straal."""
    P, I = nt["positions"], nt["indices"]
    best = None
    for t in range(0, len(I), 3):
        for a, b in ((I[t], I[t + 1]), (I[t + 1], I[t + 2]), (I[t + 2], I[t])):
            xa, xb = P[3 * a], P[3 * b]
            if xa == xb or not min(xa, xb) <= x_mm <= max(xa, xb):
                continue
            f = (x_mm - xa) / (xb - xa)
            y = P[3 * a + 1] + f * (P[3 * b + 1] - P[3 * a + 1])
            z = P[3 * a + 2] + f * (P[3 * b + 2] - P[3 * a + 2])
            r = math.hypot(y, z)
            best = r if best is None else max(best, r)
    return best


def stl(p, pad):
    nt = net(p)
    P, I = nt["positions"], nt["indices"]
    regels = ["solid as"]
    for t in range(0, len(I), 3):
        a, b, c = (P[3 * k:3 * k + 3] for k in I[t:t + 3])
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        nrm = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        lg = math.sqrt(sum(q * q for q in nrm)) or 1
        if lg < 1e-12:
            continue
        regels.append("facet normal " + " ".join(f"{q / lg:.5f}" for q in nrm) + "\n outer loop")
        regels += [f"  vertex {q[0]} {q[1]} {q[2]}" for q in (a, b, c)]
        regels.append(" endloop\nendfacet")
    regels.append("endsolid as")
    Path(pad).write_text("\n".join(regels), encoding="ascii")
    return str(pad)


# ------------------------------------------------------------------ optioneel: echt CAD-model met CadQuery
def step(p, pad):
    """Bouw het model in CadQuery (wentelen + spiebanen frezen) en schrijf STEP. Geeft het pad, of {"fout": ...}.
    Let op: de eerste keer 'import cadquery' kan op een laptop enkele minuten duren."""
    try:
        import cadquery as cq
    except ImportError:
        return {"fout": "CadQuery is niet geïnstalleerd (pip install cadquery). STL en tekening werken ook zonder."}
    pts = contour(p)
    w = cq.Workplane("XZ").polyline(pts).close()
    deel = w.revolve(360, (0, 0, 0), (1, 0, 0))
    for k in p.get("spiebanen", []):
        x0, x1 = grenzen(p)[k["segment"]]
        r = p["segmenten"][k["segment"]]["diameter_mm"] / 2
        frees = (cq.Workplane("XY", origin=((x0 + x1) / 2, 0, r - k["diepte_mm"]))
                 .slot2D(k["lengte_mm"], k["breedte_mm"]).extrude(k["diepte_mm"] + 1))
        deel = deel.cut(frees)
    cq.exporters.export(deel, str(pad))
    return {"step": str(pad), "volume_cm3_cadquery": round(deel.val().Volume() / 1000, 2)}
