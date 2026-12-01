"""balk.py - een getrapte as als balk: FEM (Euler-Bernoulli) en een snelle doorbuigingsberekening. Alleen Python.

fem(p, ...)            eindige-elementenmodel: knopen op elke overgang, lager, de kracht en hoogstens elke 5 mm.
                       Geeft verplaatsing, hoekverdraaiing, reactiekrachten en het buigend moment per knoop.
doorbuiging(p, ...)    tweemaal integreren van M / (E·I) op een fijn raster; snel genoeg voor optimalisatie (O8).
svg_grafiek(...)       een eenvoudige lijngrafiek als SVG, voor in het TCD.

De stijfheid gebruikt de volle diameter van elk segment (spiebanen niet meegenomen: kleine invloed op de doorbuiging).
"""
import math

import asmodel as AM

E_MPA = 210000.0


def I_mm4(d):
    return math.pi * d ** 4 / 64


def element_stijfheid(EI, L):
    """4x4-stijfheidsmatrix van een balkelement (vrijheidsgraden: v1, theta1, v2, theta2)."""
    k = EI / L ** 3
    return [[12 * k, 6 * L * k, -12 * k, 6 * L * k],
            [6 * L * k, 4 * L * L * k, -6 * L * k, 2 * L * L * k],
            [-12 * k, -6 * L * k, 12 * k, -6 * L * k],
            [6 * L * k, 2 * L * L * k, -6 * L * k, 4 * L * L * k]]


def _knopen(p, extra, h_max):
    xs = {0.0, AM.lengte(p)} | {x for g in AM.grenzen(p) for x in g} | {round(x, 6) for x in extra}
    xs = sorted(xs)
    uit = [xs[0]]
    for a, b in zip(xs, xs[1:]):
        n = max(1, math.ceil((b - a) / h_max - 1e-9))
        uit += [a + (b - a) * i / n for i in range(1, n + 1)]
    return uit


def _los_op_band(K, f, band=3):
    """Gauss-eliminatie voor een bandmatrix (symmetrisch positief definiet, geen pivoting nodig)."""
    n = len(f)
    K = [r[:] for r in K]
    f = f[:]
    for i in range(n):
        for j in range(i + 1, min(n, i + band + 1)):
            if K[j][i] == 0:
                continue
            m = K[j][i] / K[i][i]
            for c in range(i, min(n, i + band + 1)):
                K[j][c] -= m * K[i][c]
            f[j] -= m * f[i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = f[i] - sum(K[i][c] * x[c] for c in range(i + 1, min(n, i + band + 1)))
        x[i] = s / K[i][i]
    return x


def fem(p, F_N, xA, xB, xF, E=E_MPA, h_max=5.0, stijfheid=element_stijfheid):
    """Balk op twee steunpunten (xA, xB) met een puntlast F_N op xF. Eenheden: N, mm, MPa.
    'stijfheid' is de functie voor de elementmatrix (zo kun je in stap O6 je eigen versie gebruiken)."""
    x = _knopen(p, [xA, xB, xF], h_max)
    n = len(x)
    ndof = 2 * n
    K = [[0.0] * ndof for _ in range(ndof)]
    elementen = []
    for e in range(n - 1):
        L = x[e + 1] - x[e]
        d = p["segmenten"][AM.segment_op(p, (x[e] + x[e + 1]) / 2)]["diameter_mm"]
        ke = stijfheid(E * I_mm4(d), L)
        dofs = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for a in range(4):
            for b in range(4):
                K[dofs[a]][dofs[b]] += ke[a][b]
        elementen.append((dofs, ke))
    f = [0.0] * ndof
    iF = min(range(n), key=lambda i: abs(x[i] - xF))
    f[2 * iF] = -F_N                                       # kracht naar beneden (negatieve v)
    vast = {2 * min(range(n), key=lambda i: abs(x[i] - xA)), 2 * min(range(n), key=lambda i: abs(x[i] - xB))}
    vrij = [i for i in range(ndof) if i not in vast]
    Kr = [[K[i][j] for j in vrij] for i in vrij]
    ur = _los_op_band(Kr, [f[i] for i in vrij], band=4)
    u = [0.0] * ndof
    for i, v in zip(vrij, ur):
        u[i] = v
    reactie = {i: sum(K[i][j] * u[j] for j in range(ndof)) - f[i] for i in vast}
    iA, iB = sorted(vast)
    M = []                                                 # buigend moment per knoop uit de elementkrachten
    for dofs, ke in elementen:
        fe = [sum(ke[a][b] * u[dofs[b]] for b in range(4)) for a in range(4)]
        M.append(-fe[1])
    dofs, ke = elementen[-1]
    fe = [sum(ke[a][b] * u[dofs[b]] for b in range(4)) for a in range(4)]
    M.append(fe[3])
    v = [u[2 * i] for i in range(n)]
    th = [u[2 * i + 1] for i in range(n)]
    i_lager = [min(range(n), key=lambda i: abs(x[i] - xx)) for xx in (xA, xB)]
    return {"x": x, "v_mm": v, "theta_rad": th, "M_Nmm": M, "RA_N": reactie[iA], "RB_N": reactie[iB],
            "v_onder_kracht_mm": v[iF], "v_max_mm": min(v), "theta_lagers_rad": [th[i] for i in i_lager],
            "Mb_onder_kracht_Nm": abs(M[iF]) / 1000, "knopen": n}


def doorbuiging(p, F_N, xA, xB, xF, E=E_MPA, stap=0.5):
    """Snelle doorbuiging: kromming M/(EI) tweemaal integreren (trapeziumregel), v = 0 in beide lagers."""
    L = AM.lengte(p)
    n = int(L / stap) + 1
    xs = [i * stap for i in range(n)]
    RA = F_N * (xB - xF) / (xB - xA)
    RB = F_N - RA
    def M(x):
        m = 0.0
        if x >= xA: m += RA * (x - xA)
        if x >= xF: m -= F_N * (x - xF)
        if x >= xB: m += RB * (x - xB)
        return m
    k = [M(x) / (E * I_mm4(p["segmenten"][AM.segment_op(p, min(x, L))]["diameter_mm"])) for x in xs]
    th = [0.0]
    for i in range(1, n):
        th.append(th[-1] + (k[i - 1] + k[i]) / 2 * stap)
    v = [0.0]
    for i in range(1, n):
        v.append(v[-1] + (th[i - 1] + th[i]) / 2 * stap)
    iA, iB = round(xA / stap), round(xB / stap)
    c1 = (v[iB] - v[iA]) / (xs[iB] - xs[iA])              # lineaire correctie zodat v(xA) = v(xB) = 0
    v = [vi - v[iA] - c1 * (x - xs[iA]) for vi, x in zip(v, xs)]
    th = [t - c1 for t in th]
    iF = round(xF / stap)
    return {"x": xs, "v_mm": v, "v_onder_kracht_mm": v[iF], "theta_lagers_rad": [th[iA], th[iB]], "v_max_mm": min(v)}


def svg_grafiek(series, titel, eenheid, breedte=640, hoogte=220):
    """series = [(naam, xs, ys, kleur), ...]. Geeft een SVG-tekst met assen, nullijn en legenda."""
    alle_x = [x for _, xs, _, _ in series for x in xs]
    alle_y = [y for _, _, ys, _ in series for y in ys] + [0.0]
    x0, x1, y0, y1 = min(alle_x), max(alle_x), min(alle_y), max(alle_y)
    if y1 - y0 < 1e-12:
        y1 = y0 + 1
    m = 40
    px = lambda x: m + (x - x0) / (x1 - x0) * (breedte - 2 * m)
    py = lambda y: hoogte - 30 - (y - y0) / (y1 - y0) * (hoogte - 60)
    el = [f'<rect width="{breedte}" height="{hoogte}" fill="white"/>',
          f'<text x="{m}" y="16" font-size="12" font-weight="bold">{titel}</text>',
          f'<line x1="{m}" y1="{py(0):.1f}" x2="{breedte - m}" y2="{py(0):.1f}" stroke="#8a969e" stroke-width="0.6"/>',
          f'<text x="{breedte - m}" y="{hoogte - 8}" font-size="10" text-anchor="end">x (mm)</text>',
          f'<text x="4" y="{py(y1):.1f}" font-size="10">{y1:.3g}</text><text x="4" y="{py(y0):.1f}" font-size="10">{y0:.3g}</text>',
          f'<text x="{m}" y="{hoogte - 8}" font-size="10">{eenheid}</text>']
    for i, (naam, xs, ys, kleur) in enumerate(series):
        pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in zip(xs, ys))
        el.append(f'<polyline points="{pts}" fill="none" stroke="{kleur}" stroke-width="1.6"/>')
        el.append(f'<text x="{breedte - m}" y="{30 + 14 * i}" font-size="11" fill="{kleur}" text-anchor="end">{naam}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breedte} {hoogte}" font-family="Arial, sans-serif">'
            + "".join(el) + "</svg>")
