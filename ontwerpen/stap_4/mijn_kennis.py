"""mijn_kennis.py - stap O4: de kennistools van de ontwerpagent. Vul TODO 1 en 2 in; draai daarna  python controleer.py

De agent mag geen catalogus-, norm- of eiswaarden uit zijn geheugen halen. Hij zoekt ze op in de kennisbank
(ontwerpen/kern/kennis/) en elke uitkomst noemt zijn bron, zodat het TCD ernaar kan verwijzen.
"""
import json
import sys
from pathlib import Path

KERN = Path(__file__).resolve().parents[1] / "kern"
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
    # TODO 1: reken voor elke kandidaat (lichtste eerst) de levensduur uit:
    #             L10h = (C / P)**3 * 10**6 / (60 * n)      met C = l["C_kN"] * 1000 in newton
    #         Zet ze in een lijst 'getoetst' = [{"type", "C_kN", "L10h" (afgerond op hele uren)}, ...].
    #         Geef het EERSTE lager dat L10h_eis haalt terug als
    #             {"lager": type, "D_mm", "B_mm", "C_kN", "L10h", "eis_h": L10h_eis, "getoetst": getoetst, "bron": catalogus["_bron"]}
    #         Haalt geen enkel lager de eis: {"fout": "geen lager met boring ... haalt ... h", "getoetst": getoetst}.
    return {"fout": "TODO 1: kies_lager is nog niet gemaakt"}


def kies_spie(d_mm: float) -> dict:
    """Passende spie volgens DIN 6885 voor een as met diameter d_mm: breedte b, hoogte h en diepte t1 van de
    spiebaan in de as, met de bron."""
    tabel = json.loads((KENNIS / "spieen.json").read_text(encoding="utf-8"))
    # TODO 2: zoek de regel waarvoor d_van < d_mm <= d_tot (let op de grens: bij precies 30 mm hoort 8 x 7!).
    #         Gevonden: {"d_mm", "b_mm", "h_mm", "t1_mm", "bron": tabel["_bron"]}.
    #         Niet gevonden: {"fout": "asdiameter ... valt buiten de tabel (17 < d <= 58 mm)"}.
    return {"fout": "TODO 2: kies_spie is nog niet gemaakt"}


def materiaal(naam: str) -> dict:
    """Materiaalgegevens (vloeigrens, treksterkte, E-modulus, dichtheid) met bron. naam bijv. 'C45'."""
    return K.materiaal(naam)


TOOLS = {f.__name__: f for f in (zoek_kennis, kies_lager, kies_spie, materiaal)}
