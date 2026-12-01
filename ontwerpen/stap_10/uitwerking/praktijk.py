"""praktijk.py - UITWERKING van stap O10 (vergelijk met je eigen mijn_praktijk.py).
Vul TODO 1 en 2 in; draai daarna  python controleer.py

Elke student krijgt dezelfde soort opdracht (de aandrijfas van een rollenbaan) met eigen getallen. De docent krijgt per
student de uitkomsten: d_min, de lichtste haalbare as en het lager. Varianten zonder haalbaar ontwerp worden niet
uitgedeeld. Dezelfde seed geeft altijd dezelfde opdrachten (reproduceerbaar).
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kern"))
import asmodel as AM  # noqa: E402
import ontwerpruimte as OR  # noqa: E402
import rekenen as RK  # noqa: E402

KEUZES = {"vermogen_kW": [0.55, 0.75, 1.1, 1.5], "toerental_omw_min": [30, 40, 50, 60], "kettingwiel_d_mm": [120, 150, 180],
          "materiaal": ["C45", "S355J2", "42CrMo4"], "belastinggeval": ["kettingwiel", "kettingwiel", "kettingwiel", "tandwiel"]}


def maak_variant(seed, nr, poging=0):
    """De opdracht voor student nr: de basisopdracht met andere getallen. Zelfde (seed, nr, poging) = zelfde opdracht."""
    opd = AM.opdracht(origineel=True)
    rnd = random.Random(seed * 100000 + nr * 100 + poging)
    for k, opties in KEUZES.items():
        opd[k] = rnd.choice(opties)
    opd["naam"] = f"Aandrijfas rollenbaan RB-{nr:02d}"
    opd["tekeningnr"] = f"RB-{nr:02d}-001"
    opd["student"] = nr
    return opd


def nakijkregel(opd):
    """Het nakijkmodel voor één opdracht: {"student", "d_min_mm", "haalbaar", "keuzes", "massa_kg", "lager"}."""
    r = RK.uit_opdracht(opd, AM.materialen())
    keuzes, uitkomst, _ = OR.optimum(opd)
    return {"student": opd.get("student"), "d_min_mm": r["d_min_mm"], "haalbaar": uitkomst is not None, "keuzes": keuzes,
            "massa_kg": uitkomst["massa_kg"] if uitkomst else None, "lager": uitkomst["lager"] if uitkomst else None}


def varianten(seed, aantal):
    """Maak 'aantal' opdrachten met een haalbaar ontwerp; een onhaalbare variant wordt opnieuw getrokken."""
    uit = []
    for nr in range(1, aantal + 1):
        for poging in range(10):
            opd = maak_variant(seed, nr, poging)
            regel = nakijkregel(opd)
            if regel["haalbaar"]:
                uit.append((opd, regel))
                break
    return uit
