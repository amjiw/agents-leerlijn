"""kennis_tools.py - UITWERKING van stap O4 (vergelijk met je eigen mijn_kennis.py).

De agent mag geen catalogus-, norm- of eiswaarden uit zijn geheugen halen. Hij zoekt ze op in de kennisbank
(ontwerpen/kern/kennis/) en elke uitkomst noemt zijn bron, zodat het TCD ernaar kan verwijzen.
"""
import json
import sys
from pathlib import Path

KERN = Path(__file__).resolve().parents[2] / "kern"
sys.path.insert(0, str(KERN))
import kennis as K  # noqa: E402

KENNIS = KERN / "kennis"


def zoek_kennis(vraag: str) -> dict:
    """Zoek in de ontwerpregels (levensduur van lagers, spieën, schouders, toelaatbare spanning, doorbuiging,
    belastinggevallen, revisies). Geeft de twee best passende passages, elk met kop en bron."""
    gevonden = K.zoek(vraag)
    return {"passages": gevonden} if gevonden else {"fout": "niets gevonden; gebruik woorden als 'levensduur', 'spie', 'schouder'"}


def kies_lager(boring_mm: float, P_N: float, n_omw_min: float, L10h_eis: float) -> dict:
    """Kies het lichtste groefkogellager met deze boring (mm) dat bij lagerbelasting P_N (newton) en toerental
    n_omw_min de levensduur L10h_eis (uren) haalt. Geeft het lagertype, de levensduur van elke kandidaat en de bron."""
    catalogus = json.loads((KENNIS / "lagers.json").read_text(encoding="utf-8"))
    kandidaten = sorted((l for l in catalogus["lagers"] if l["d"] == boring_mm), key=lambda l: l["massa_kg"])
    if not kandidaten:
        return {"fout": f"geen lager met boring {boring_mm} mm. Boringen: {sorted({l['d'] for l in catalogus['lagers']})}"}
    getoetst = [{"type": l["type"], "C_kN": l["C_kN"], "L10h": round((l["C_kN"] * 1000 / P_N) ** 3 * 1e6 / (60 * n_omw_min))}
                for l in kandidaten]
    for l, g in zip(kandidaten, getoetst):
        if g["L10h"] >= L10h_eis:
            return {"lager": l["type"], "D_mm": l["D"], "B_mm": l["B"], "C_kN": l["C_kN"], "L10h": g["L10h"],
                    "eis_h": L10h_eis, "getoetst": getoetst, "bron": catalogus["_bron"]}
    return {"fout": f"geen lager met boring {boring_mm:g} mm haalt {L10h_eis:g} h", "getoetst": getoetst}


def kies_spie(d_mm: float) -> dict:
    """Passende spie volgens DIN 6885 voor een as met diameter d_mm: breedte b, hoogte h en diepte t1 van de
    spiebaan in de as, met de bron."""
    tabel = json.loads((KENNIS / "spieen.json").read_text(encoding="utf-8"))
    for s in tabel["spieen"]:
        if s["d_van"] < d_mm <= s["d_tot"]:
            return {"d_mm": d_mm, "b_mm": s["b"], "h_mm": s["h"], "t1_mm": s["t1"], "bron": tabel["_bron"]}
    return {"fout": f"asdiameter {d_mm:g} mm valt buiten de tabel (17 < d <= 58 mm)"}


def materiaal(naam: str) -> dict:
    """Materiaalgegevens (vloeigrens, treksterkte, E-modulus, dichtheid) met bron. naam bijv. 'C45'."""
    return K.materiaal(naam)


TOOLS = {f.__name__: f for f in (zoek_kennis, kies_lager, kies_spie, materiaal)}
