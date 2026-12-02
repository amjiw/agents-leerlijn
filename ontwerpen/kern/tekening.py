"""tekening.py - 2D-werktekening (SVG, A3 liggend) van de as, rechtstreeks uit de parameters. Geen extra pakketten.

Inhoud: vooraanzicht met hartlijn, afschuiningen en spiebanen (met gedeeltelijke doorsnede), diametermaten,
kettingmaten en totale lengte, een doorsnede per spiebaan, een titelblok (materiaal, schaal, toleranties,
projectiesymbool) en een stempel 'CONCEPT'. maatcontrole() meet elke maat terug in het 3D-net.
"""
import html
import math

import asmodel as AM

B, H = 420, 297                     # A3 liggend, in mm
DONKER, BLAUW, ROOD, GRIJS = "#1b2329", "#1f5f8b", "#b42318", "#8a969e"


def _nl(x):
    return f"{x:g}".replace(".", ",")


def _schaal(L, D):
    for s, tekst in ((2, "2:1"), (1, "1:1"), (0.5, "1:2"), (0.4, "1:2,5"), (0.2, "1:5"), (0.1, "1:10")):
        if s * L <= 360 and s * D <= 120:
            return s, tekst
    return 0.05, "1:20"


SCHALEN = {"2:1": 2, "1:1": 1, "1:2": 0.5, "1:2,5": 0.4, "1:5": 0.2, "1:10": 0.1, "1:20": 0.05}


def teken(p, titel="As", tekeningnr="", materiaal="", d_min=None, schaal=None, stempel=True):
    """Geeft (svg_tekst, maten). maten = lijst {"maat", "waarde"} van alles wat op de tekening staat.
    schaal: None = automatisch passend, of een van SCHALEN (bijv. "1:2"). stempel=False alleen na vrijgave (O9)."""
    seg = p["segmenten"]
    g = AM.grenzen(p)
    L = AM.lengte(p)
    D = max(s["diameter_mm"] for s in seg)
    s, schaaltekst = _schaal(L, D) if schaal is None else (SCHALEN[schaal], schaal)
    X0, Y0 = 20 + (B - 30 - s * L) / 2, 105
    px = lambda x: X0 + s * x
    py = lambda r: Y0 - s * r
    el, maten = [], []
    lijn = lambda x1, y1, x2, y2, kl=DONKER, w=0.5, extra="": el.append(
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{kl}" stroke-width="{w}" {extra}/>')
    tekst = lambda x, y, t, grootte=3.5, kl=DONKER, anker="middle", extra="": el.append(
        f'<text x="{x:.2f}" y="{y:.2f}" font-size="{grootte}" fill="{kl}" text-anchor="{anker}" {extra}>{html.escape(t)}</text>')

    def maatlijn(x1, y1, x2, y2, t, kl=BLAUW, draai=False):
        el.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{kl}" stroke-width="0.25" '
                  f'marker-start="url(#pijl)" marker-end="url(#pijl)"/>')
        xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
        if draai:
            tekst(xm - 1.2, ym, t, 3.2, kl, extra=f'transform="rotate(-90 {xm - 1.2:.2f} {ym:.2f})"')
        else:
            tekst(xm, ym - 1.2, t, 3.2, kl)

    # kader en titelblok
    el.append(f'<rect x="20" y="10" width="{B - 30}" height="{H - 20}" fill="none" stroke="{DONKER}" stroke-width="0.7"/>')
    tx, ty = B - 10 - 180, H - 10 - 36
    el.append(f'<rect x="{tx}" y="{ty}" width="180" height="36" fill="none" stroke="{DONKER}" stroke-width="0.5"/>')
    for yy in (9, 18, 27):
        lijn(tx, ty + yy, tx + 180, ty + yy, w=0.25)
    lijn(tx + 110, ty, tx + 110, ty + 36, w=0.25)
    tekst(tx + 2, ty + 6.5, titel, 4.5, anker="start", extra='font-weight="bold"')
    tekst(tx + 112, ty + 6.5, f"Tekeningnr. {tekeningnr}", 3.2, anker="start")
    tekst(tx + 2, ty + 15.5, f"Materiaal: {materiaal}", 3.2, anker="start")
    tekst(tx + 112, ty + 15.5, f"Schaal {schaaltekst}", 3.2, anker="start")
    tekst(tx + 2, ty + 24.5, "Maten in mm · algemene toleranties ISO 2768-m", 2.6, anker="start")
    tekst(tx + 112, ty + 24.5, "Formaat A3", 3.2, anker="start")
    tekst(tx + 2, ty + 33.5, "Getekend: agent (concept) · gecontroleerd: — · vrijgegeven: —", 2.8, anker="start")
    # projectiesymbool (Europese projectie): kegel van opzij en cirkels
    # rij van ty + 27 tot ty + 36: het symbool blijft 1,5 mm van beide lijnen af
    sx, sy = tx + 160, ty + 31.5
    el.append(f'<polygon points="{sx - 9},{sy - 1.5} {sx - 3},{sy - 3} {sx - 3},{sy + 3} {sx - 9},{sy + 1.5}" fill="none" stroke="{DONKER}" stroke-width="0.3"/>')
    el.append(f'<circle cx="{sx + 4}" cy="{sy}" r="3" fill="none" stroke="{DONKER}" stroke-width="0.3"/>')
    el.append(f'<circle cx="{sx + 4}" cy="{sy}" r="1.5" fill="none" stroke="{DONKER}" stroke-width="0.3"/>')
    for x1, x2 in ((sx - 10.5, sx - 1.5), (sx + 0, sx + 8)):
        lijn(x1, sy, x2, sy, w=0.15, extra='stroke-dasharray="2 0.6 0.6 0.6"')
    # stempel
    if stempel is True:
        el.append(f'<rect x="{tx}" y="{ty - 14}" width="180" height="10" fill="none" stroke="{ROOD}" stroke-width="0.6"/>')
        tekst(tx + 90, ty - 7.3, "CONCEPT – door een AI-agent gegenereerd, niet vrijgegeven", 3.6, ROOD, extra='font-weight="bold"')
    elif stempel:                                         # vrijgavetekst (stap O9)
        el.append(f'<rect x="{tx}" y="{ty - 14}" width="180" height="10" fill="none" stroke="#2e7d4f" stroke-width="0.6"/>')
        tekst(tx + 90, ty - 7.3, stempel, 3.6, "#2e7d4f", extra='font-weight="bold"')

    # hartlijn, onderbroken waar de diametertekst staat (de tekst staat links van de maatlijn, zie onder)
    def _xm_diam(x0, x1):
        lg = x1 - x0
        return x0 + (0.22 * lg if lg > 30 else 0.5 * lg)
    gaten = sorted((px(_xm_diam(x0, x1)) - 4.6, px(_xm_diam(x0, x1)) + 0.6) for x0, x1 in g)
    xa = px(0) - 6
    for ga, gb in gaten + [(px(L) + 6, px(L) + 6)]:
        if ga > xa:
            lijn(xa, Y0, ga, Y0, w=0.25, extra='stroke-dasharray="8 1.5 1.5 1.5"')
        xa = max(xa, gb)
    # contour boven en onder
    pts = AM.contour(p)
    afr = {round(a["x"], 6): a for a in AM.afrondingen(p)}
    for teken_ in (1, -1):
        # de contour als pad; in elke schouder een boog met de afronding (de hoek ligt aan de kant van het dunne segment)
        yv = lambda r: Y0 - teken_ * s * r
        d, vorige = [], None
        for x, r in pts[1:-1]:
            a = afr.get(round(x, 6))
            if a and a["R"] > 0 and abs(r - a["r_klein"]) < 1e-9:
                R, sweep = a["R"], 0 if teken_ == 1 else 1
                if a["kant"] == "links":          # dun segment links: eerst over de cilinder, dan omhoog langs het vlak
                    d += [f"L {px(x - R):.2f} {yv(r):.2f}", f"A {s * R:.2f} {s * R:.2f} 0 0 {sweep} {px(x):.2f} {yv(r + R):.2f}"]
                else:                             # dun segment rechts: langs het vlak omlaag, dan de cilinder op
                    d += [f"L {px(x):.2f} {yv(r + R):.2f}", f"A {s * R:.2f} {s * R:.2f} 0 0 {sweep} {px(x + R):.2f} {yv(r):.2f}"]
            else:
                d.append(f"{'M' if not d else 'L'} {px(x):.2f} {yv(r):.2f}")
        el.append(f'<path d="{" ".join(d)}" fill="none" stroke="{DONKER}" stroke-width="0.7"/>')
    # elke afronding krijgt een eigen maat met aanhaallijn (een algemene noot in het titelblok zie je naast de as niet)
    for a in afr.values():
        if a["R"] == 0:
            tekst(px(a["x"]), py(a["r_klein"] + a["h"]) - 16, "geen afronding mogelijk", 2.6, ROOD)
        else:                                     # elke afronding krijgt een eigen maat
            dx = -1 if a["kant"] == "links" else 1
            hoek = math.radians(45)
            ax = px(a["x"] + dx * a["R"] * (1 - math.cos(hoek)))
            ay = py(a["r_klein"] + a["R"] * (1 - math.sin(hoek)))
            r_groot = a["r_klein"] + a["h"]
            kx, ky = ax + dx * 7, py(r_groot) - 16
            el.append(f'<polyline points="{ax:.2f},{ay:.2f} {kx:.2f},{ky:.2f} {kx + dx * 9:.2f},{ky:.2f}" fill="none" '
                      f'stroke="{DONKER}" stroke-width="0.25" marker-start="url(#pijlz)"/>')
            tekst(kx + (0.5 if dx > 0 else -0.5), ky - 1, f"R{_nl(a['R'])}", 3, anker="start" if dx > 0 else "end")
        maten.append({"maat": f"afronding x = {_nl(a['x'])}", "waarde": a["R"]})
    # verticale lijnen: uiteinden, afschuiningen, schouders
    for (x1, r1), (x2, r2) in zip(pts, pts[1:]):
        if x1 == x2 and min(r1, r2) > 0:
            lijn(px(x1), py(max(r1, r2)), px(x1), py(-max(r1, r2)), w=0.7)
    c = p.get("afschuining_mm", 1.0)
    if c > 0:
        for x, r in ((c, seg[0]["diameter_mm"] / 2), (L - c, seg[-1]["diameter_mm"] / 2)):
            lijn(px(x), py(r), px(x), py(-r), w=0.35)
        lijn(px(0), py(seg[0]["diameter_mm"] / 2 - c), px(0), py(-(seg[0]["diameter_mm"] / 2 - c)), w=0.7)
        lijn(px(L), py(seg[-1]["diameter_mm"] / 2 - c), px(L), py(-(seg[-1]["diameter_mm"] / 2 - c)), w=0.7)
        # aanhaallijn: van het midden van de afschuining schuin omhoog, dan een korte horizontale lijn met de tekst erop
        r0 = seg[0]["diameter_mm"] / 2
        ax, ay = px(c / 2), py(r0 - c / 2)
        kx, ky = ax + 4, py(r0) - 8
        el.append(f'<polyline points="{ax:.2f},{ay:.2f} {kx:.2f},{ky:.2f} {kx + 16:.2f},{ky:.2f}" fill="none" stroke="{DONKER}" '
                  f'stroke-width="0.25" marker-start="url(#pijlz)"/>')
        tekst(kx + 0.5, ky - 1, f"2× {_nl(c)} × 45°", 3, anker="start")
        maten.append({"maat": "afschuining", "waarde": c})

    # spiebanen: gedeeltelijke doorsnede (diepte) en een doorsnede erboven
    for j, k in enumerate(p.get("spiebanen", [])):
        x0, x1 = g[k["segment"]]
        xm, r = (x0 + x1) / 2, seg[k["segment"]]["diameter_mm"] / 2
        a, b2 = xm - k["lengte_mm"] / 2, xm + k["lengte_mm"] / 2
        el.append(f'<polyline points="{px(a):.2f},{py(r):.2f} {px(a):.2f},{py(r - k["diepte_mm"]):.2f} '
                  f'{px(b2):.2f},{py(r - k["diepte_mm"]):.2f} {px(b2):.2f},{py(r):.2f}" fill="none" stroke="{DONKER}" stroke-width="0.35" '
                  f'stroke-dasharray="2 1"/>')                    # verborgen lijn: de spiebaan is niet direct zichtbaar
        letter = "ABCDEF"[j]
        # doorsnedelijn
        for yy in (py(r) - 4, py(-r) + 4):
            lijn(px(xm), yy - 2.5 if yy < Y0 else yy, px(xm), yy if yy < Y0 else yy + 2.5, w=0.7)
        lijn(px(xm), py(r) - 4, px(xm), py(-r) + 4, w=0.2, extra='stroke-dasharray="6 1 1 1"')   # snijlijn (dun)
        tekst(px(xm) + 2, py(r) - 6, letter, 3.5)
        tekst(px(xm) + 2, py(-r) + 7, letter, 3.5)
        # de doorsnede zelf, boven het aanzicht
        cx, cy, R = px(xm), 38, s * r
        R2 = max(R, 9)
        f = R2 / R
        hb, t = k["breedte_mm"] / 2 * s * f, k["diepte_mm"] * s * f
        top = cy - math.sqrt(max(R2 * R2 - hb * hb, 0))
        boog = (f'M {cx - hb:.2f} {top:.2f} A {R2:.2f} {R2:.2f} 0 1 0 {cx + hb:.2f} {top:.2f} '
                f'L {cx + hb:.2f} {cy - R2 + t:.2f} L {cx - hb:.2f} {cy - R2 + t:.2f} Z')
        el.append(f'<path d="{boog}" fill="url(#arcering)" stroke="{DONKER}" stroke-width="0.5"/>')
        lijn(cx - R2 - 3, cy, cx + R2 + 3, cy, w=0.2, extra='stroke-dasharray="4 1 1 1"')
        lijn(cx, cy - R2 - 3, cx, cy + R2 + 3, w=0.2, extra='stroke-dasharray="4 1 1 1"')
        sf = s * f
        tekst(cx, cy + R2 + 7.5, f"{letter}–{letter} (" + (f"{_nl(round(sf, 1))}:1" if sf >= 1 else f"1:{_nl(round(1 / sf, 1))}") + ")", 3.2)
        tekst(cx + R2 + 2, cy - R2 + t / 2 + 1, f"t1 = {_nl(k['diepte_mm'])}", 3, BLAUW, anker="start")
        tekst(px(xm), py(r) - 10 if j % 2 == 0 else py(r) - 14,
              f"spiebaan {_nl(k['breedte_mm'])} × {_nl(k['lengte_mm'])}", 3, BLAUW)
        maten += [{"maat": f"spiebaan {j} breedte", "waarde": k["breedte_mm"]},
                  {"maat": f"spiebaan {j} lengte", "waarde": k["lengte_mm"]},
                  {"maat": f"spiebaan {j} diepte", "waarde": k["diepte_mm"]}]

    # diametermaten in het werkstuk
    for i, ((x0, x1), sg) in enumerate(zip(g, seg)):
        r = sg["diameter_mm"] / 2
        lg = x1 - x0
        xm = x0 + (0.22 * lg if lg > 30 else 0.5 * lg)
        kl = ROOD if d_min and sg["diameter_mm"] < d_min else BLAUW
        maatlijn(px(xm), py(r), px(xm), py(-r), f"Ø{_nl(sg['diameter_mm'])}", kl, draai=True)
        maten.append({"maat": f"Ø segment {i}", "waarde": sg["diameter_mm"]})
    # kettingmaten en totale lengte onder het aanzicht
    y1, y2 = py(-D / 2) + 10, py(-D / 2) + 20
    # maathulplijn: 1 mm vrij van de contour en 2 mm voorbij de maatlijn waar hij bij hoort. Alleen de uiteinden
    # (x = 0 en x = L) horen ook bij de totale lengte en lopen door tot voorbij die maatlijn.
    def r_onder(x):
        return max(sg["diameter_mm"] / 2 for (a, b), sg in zip(g, seg) if a - 1e-9 <= x <= b + 1e-9)
    for x in sorted({round(v, 6) for ab in g for v in ab}):
        eind = y2 + 2 if x in (0, round(L, 6)) else y1 + 2
        lijn(px(x), py(-r_onder(x)) + 1, px(x), eind, GRIJS, 0.2)
    for i, ((x0, x1), sg) in enumerate(zip(g, seg)):
        maatlijn(px(x0), y1, px(x1), y1, _nl(sg["lengte_mm"]))
        maten.append({"maat": f"lengte segment {i}", "waarde": sg["lengte_mm"]})
    maatlijn(px(0), y2, px(L), y2, _nl(L))
    maten.append({"maat": "totale lengte", "waarde": L})
    # benamingen van de segmenten (klein, onder de maten)
    for i, ((x0, x1), sg) in enumerate(zip(g, seg)):
        if sg.get("naam"):
            tekst(px((x0 + x1) / 2), y2 + 7 + 3.5 * (i % 2), sg["naam"], 2.4, GRIJS)

    # pijlpunt: gesloten en gevuld, 3 mm lang, tophoek 30° (breedte 2 · 3 · tan 15° = 1,6 mm), vaste maat in mm
    pijl = lambda naam, kl: (f'<marker id="{naam}" viewBox="0 0 3 1.6" refX="3" refY="0.8" markerWidth="3" markerHeight="1.6" '
                             f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L3,0.8 L0,1.6 z" fill="{kl}"/></marker>')
    defs = (f'<defs>{pijl("pijl", BLAUW)}{pijl("pijlz", DONKER)}'
            f'<pattern id="arcering" width="2" height="2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="2" stroke="{DONKER}" stroke-width="0.25"/></pattern></defs>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="{B}mm" height="{H}mm" '
           f'font-family="Arial, Helvetica, sans-serif">{defs}<rect width="{B}" height="{H}" fill="white"/>'
           + "".join(el) + "</svg>")
    return svg, maten


def maatcontrole(p, maten, nt=None):
    """Meet elke diameter- en lengtemaat van de tekening terug in het 3D-net. Geeft een lijst regels met 'ok'."""
    nt = nt or AM.net(p)
    xs = sorted({round(nt["positions"][i], 3) for i in range(0, len(nt["positions"]), 3)})
    gemeten_L = xs[-1] - xs[0]
    g = AM.grenzen(p)
    uit = []
    for m in maten:
        naam, w = m["maat"], m["waarde"]
        if naam.startswith("Ø segment"):
            i = int(naam.split()[-1])
            x0, x1 = g[i]
            r = AM.straal_op(nt, x0 + 0.5 * (x1 - x0))
            gem = round(2 * r, 2) if r else None
        elif naam.startswith("lengte segment"):
            i = int(naam.split()[-1])
            x0, x1 = g[i]
            # het segment loopt van grens tot grens: meet de straal net binnen beide grenzen (moet gelijk zijn)
            ra, rb = AM.straal_op(nt, x0 + 0.01), AM.straal_op(nt, x1 - 0.01)
            gem = round(x1 - x0, 2) if ra and rb and abs(ra - rb) < 0.6 + p.get("afschuining_mm", 1) else None
        elif naam == "totale lengte":
            gem = round(gemeten_L, 2)
        else:
            continue                                     # spiebanen en afschuining: zie de doorsnede op de tekening
        uit.append({"maat": naam, "tekening": w, "gemeten": gem, "ok": gem is not None and abs(gem - w) < 0.02 * max(1, w / 50)})
    return uit


def afrondingscontrole(p, svg):
    """Leest de tekening (SVG) en controleert per overgang tussen twee diameters:
    1. staat er in de contour een afronding met de juiste straal (boven en onder)?
    2. is die straal bemaat met een eigen maat "R.." op de tekening?
    Geeft een lijst {"x", "R", "afronding", "bemaat", "toelichting"}."""
    import re
    afr = AM.afrondingen(p)
    m = re.search(r">Schaal ([0-9:,]+)<", svg)
    s = SCHALEN.get(m.group(1), 1) if m else 1
    paden = [d for d in re.findall(r'<path d="([^"]+)" fill="none" stroke="[^"]+" stroke-width="0.7"', svg)]
    stralen = [[round(float(r) / s, 2) for r in re.findall(r"A ([\d.]+) [\d.]+ 0 0 [01]", d)] for d in paden]
    verwacht = [a["R"] for a in afr if a["R"] > 0]
    maten = re.findall(r">R([0-9,]+)<", svg)
    nodig = {}
    uit, k = [], 0
    for a in afr:
        R = a["R"]
        if R == 0:
            uit.append({"x": a["x"], "R": 0, "afronding": False, "bemaat": False, "toelichting": a["reden"]})
            continue
        getekend = len(stralen) >= 2 and all(len(z) > k and abs(z[k] - R) < 0.01 for z in stralen[:2])
        k += 1
        nodig[_nl(R)] = nodig.get(_nl(R), 0) + 1          # elke overgang met deze straal heeft een eigen maat nodig
        bemaat = maten.count(_nl(R)) >= nodig[_nl(R)]
        uit.append({"x": a["x"], "R": R, "afronding": getekend, "bemaat": bemaat,
                    "toelichting": f"R{_nl(R)}; {a['reden']}"})
    return uit
