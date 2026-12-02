"""ontwerpruimte.py - de ontwerpruimte van de aandrijfas voor optimalisatie (stap O8).

Keuzes: lagerboring (lager uit de catalogus), boring van het kettingwiel, boring van de koppeling en de diameter van
het tussenstuk. De schouder is altijd 3 mm hoger dan de kettingwielzitting; de lengtes komen uit de opdracht.
Doel: zo licht mogelijk (as plus twee lagers), binnen alle eisen:
  M montage: koppeling ≤ lager, lager + 2 × lagerschouder ≤ tussenstuk ≤ kettingwiel − 1 (alles schuift er van rechts overheen, met schouders)
  N spieën volgens DIN 6885 voor kettingwiel en koppeling
  S sterkte: von Mises ≤ Re / S in elke doorsnede (om de 2,5 mm, met spiebanen)
  L lagerlevensduur ≥ de eis uit de kennisbank
  K stijfheid: doorbuiging onder het wiel ≤ 0,1 mm en hoekverdraaiing in de lagers ≤ 0,001 rad
optimum() zoekt alle combinaties af (systematisch); dat is de referentie voor de agent.
"""
import itertools
import math

import asmodel as AM
import balk as BK
import kennis as K
import rekenen as RK

LAGERBORINGEN = [25, 30, 35, 40]
L10H_EIS = 50000


def keuzeruimte():
    comp = K.componenten()
    return {"lager_boring": LAGERBORINGEN, "kettingwiel_boring": [k["boring_mm"] for k in comp["kettingwielen"]],
            "koppeling_boring": [k["boring_mm"] for k in comp["koppelingen"]], "tussenstuk_d": list(range(27, 40))}


def ontwerp(opd, keuzes):
    """De parameterset van de as bij deze keuzes (lengtes uit de opdracht)."""
    lengte = {c["soort"]: c["lengte_mm"] for c in opd["componenten"]}
    lb, kb, cb, dt = (keuzes[k] for k in ("lager_boring", "kettingwiel_boring", "koppeling_boring", "tussenstuk_d"))
    seg = [{"naam": "lagerzitting A", "lengte_mm": lengte["lager"], "diameter_mm": lb},
           {"naam": "schouder", "lengte_mm": lengte["schouder"], "diameter_mm": kb + 3},
           {"naam": "kettingwielzitting", "lengte_mm": lengte["kettingwiel"], "diameter_mm": kb},
           {"naam": "tussenstuk", "lengte_mm": lengte["tussenstuk"], "diameter_mm": dt},
           {"naam": "lagerzitting B", "lengte_mm": lengte["lager"], "diameter_mm": lb},
           {"naam": "koppelingstap", "lengte_mm": lengte["koppeling"], "diameter_mm": cb}]
    spie = []
    for i, d, l in ((2, kb, lengte["kettingwiel"] - 9), (5, cb, lengte["koppeling"] - 10)):
        s = K.kies_spie(d)
        if "fout" not in s:
            spie.append({"segment": i, "breedte_mm": s["b_mm"], "diepte_mm": s["t1_mm"], "lengte_mm": l})
    return {"segmenten": seg, "spiebanen": spie, "afschuining_mm": 1.0}


def evalueer(opd, keuzes):
    """{"haalbaar", "massa_kg", "schendingen": [...], "lager"}; snelle controles eerst."""
    ruimte = keuzeruimte()
    for k, opties in ruimte.items():
        if keuzes.get(k) not in opties:
            return {"haalbaar": False, "massa_kg": None, "schendingen": [f"{k} = {keuzes.get(k)!r} is geen optie; kies uit {opties}"]}
    lb, kb, cb, dt = (keuzes[k] for k in ("lager_boring", "kettingwiel_boring", "koppeling_boring", "tussenstuk_d"))
    s = []
    if not cb <= lb:
        s.append(f"M: koppelingsboring {cb} moet ≤ lagerboring {lb} (het lager schuift over de koppelingstap)")
    h_min = opd.get("lagerschouder_min_mm", 2.0)
    if not lb + 2 * h_min <= dt:
        s.append(f"M: tussenstuk Ø{dt} moet ≥ lagerboring + 2 × lagerschouder = {lb + 2 * h_min:g} (schouder voor lager B, E6)")
    if not dt <= kb - 1:
        s.append(f"M: tussenstuk Ø{dt} moet ≤ kettingwielboring − 1 = {kb - 1} (het wiel schuift over het tussenstuk)")
    for naam, d in (("kettingwiel", kb), ("koppeling", cb)):
        if "fout" in K.kies_spie(d):
            s.append(f"N: geen spie volgens DIN 6885 voor Ø{d} ({naam})")
    if s:
        return {"haalbaar": False, "massa_kg": None, "schendingen": s}
    p = ontwerp(opd, keuzes)
    mat = AM.materialen()[opd["materiaal"]]
    geval = opd.get("belastinggeval", "kettingwiel")
    r = RK.asberekening(opd["vermogen_kW"], opd["toerental_omw_min"], opd["kettingwiel_d_mm"], opd["kettingwiel_a_mm"],
                        opd["lagerafstand_mm"], mat["vloeigrens_MPa"], opd["veiligheid"], geval)
    pos = AM.lagerposities(p)
    xA, xB = pos["lagers_x_mm"]
    xkw = pos["kettingwiel_x_mm"]
    toel = mat["vloeigrens_MPa"] / opd["veiligheid"]
    sv_max, x_max = 0.0, 0.0
    x = 1.25
    while x < AM.lengte(p):
        ds = AM.doorsnede(p, x)
        m = RK.momenten_op(x, xA, xB, xkw, r["F_N"], r["T_Nm"], AM.lengte(p))
        sv = math.sqrt((m["Mb_Nm"] * 1000 / ds["W_b_mm3"]) ** 2 + 3 * (m["T_Nm"] * 1000 / ds["W_t_mm3"]) ** 2)
        if sv > sv_max:
            sv_max, x_max = sv, x
        x += 2.5
    if sv_max > toel:
        s.append(f"S: von Mises {sv_max:.0f} MPa bij x = {x_max:g} mm > toelaatbaar {toel:.0f} MPa")
    lager = K.kies_lager(lb, max(r["RA_N"], r["RB_N"]), opd["toerental_omw_min"], L10H_EIS)
    if "fout" in lager:
        s.append(f"L: geen lager met boring {lb} mm haalt {L10H_EIS} h")
    d = BK.doorbuiging(p, r["F_N"], xA, xB, xkw)
    v, th = abs(d["v_onder_kracht_mm"]), max(abs(t) for t in d["theta_lagers_rad"])
    if v > 0.1:
        s.append(f"K: doorbuiging {v:.3f} mm > 0,1 mm")
    if th > 0.001:
        s.append(f"K: hoekverdraaiing {th:.5f} rad > 0,001 rad")
    massa_as = AM.massa(p, mat["dichtheid_kg_m3"])["massa_kg"]
    massa_lagers = 0.0
    if "fout" not in lager:
        massa_lagers = 2 * next(l["massa_kg"] for l in K._json("lagers.json")["lagers"] if l["type"] == lager["lager"])
    return {"haalbaar": not s, "massa_kg": round(massa_as + massa_lagers, 3), "massa_as_kg": massa_as,
            "lager": lager.get("lager"), "sv_max_MPa": round(sv_max, 1), "doorbuiging_mm": round(v, 4),
            "hoek_rad": round(th, 5), "schendingen": s}


def optimum(opd):
    """Systematisch: alle combinaties. Geeft (beste keuzes, uitkomst, aantal evaluaties) of (None, None, n)."""
    ruimte = keuzeruimte()
    beste, n = (None, None), 0
    for combinatie in itertools.product(*ruimte.values()):
        keuzes = dict(zip(ruimte, combinatie))
        u = evalueer(opd, keuzes)
        n += 1
        if u["haalbaar"] and (beste[1] is None or u["massa_kg"] < beste[1]["massa_kg"]):
            beste = (keuzes, u)
    return beste[0], beste[1], n


def opdracht_bij(opd, keuzes):
    """De opdracht met de gekozen onderdelen (lager, kettingwiel en koppeling met de gekozen boring en spie)."""
    import json
    nieuw = json.loads(json.dumps(opd))
    p = ontwerp(opd, keuzes)
    spie = {k["segment"]: k for k in p["spiebanen"]}
    boring = {"lager": keuzes["lager_boring"], "kettingwiel": keuzes["kettingwiel_boring"], "koppeling": keuzes["koppeling_boring"]}
    for i, c in enumerate(nieuw["componenten"]):
        if c["soort"] in boring:
            c["boring_mm"] = boring[c["soort"]]
            if i in spie:
                c["spie"] = {x: spie[i][x] for x in ("breedte_mm", "diepte_mm", "lengte_mm")}
            c["uitleg"] = f"{c['soort']}, boring {boring[c['soort']]} mm (gekozen bij de optimalisatie)"
    return nieuw
