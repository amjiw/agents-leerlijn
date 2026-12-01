"""controleer.py - werkt stap 4? Controleert mijn_kennis.py (of met --uitwerking de uitwerking) en de beoordelaar.

  python controleer.py
  python controleer.py --uitwerking
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

C.kop(4, "uitwerking/kennis.py" if C.UITW else "mijn_kennis.py")
K = C.laad("kennis_onder_test", HIER / ("uitwerking/kennis.py" if C.UITW else "mijn_kennis.py"))
p = {"bron": "x", "kop": "Afschuiving van een pen", "tekst": "De pen is dubbelsnedig belast."}
C.check(K.score("pen dubbelsnedig", p) == 4, f"score('pen dubbelsnedig', passage) = {K.score('pen dubbelsnedig', p)} (verwacht 4)",
        "TODO 1: 'pen' en 'dubbelsnedig' staan in de tekst (2) en 'pen' in het kopje (2 x 1)")
r = K.zoek("pen dubbelsnedig gaffel", bron="richtlijn_berekeningen")
C.check(bool(r) and r[0]["kop"] == "Afschuiving van een pen" and all(x["bron"] == "richtlijn_berekeningen" for x in r),
        f"zoek met bronfilter: {[x['kop'] for x in r]}", "TODO 2: filter op bron en sorteer op score, hoogste eerst")
r = K.zoek("veiligheidsfactor eisen getoetst", bron="rubric")
C.check(bool(r) and r[0]["kop"].startswith("R3"), f"zoek in de rubric: eerste treffer {r[0]['kop'] if r else None!r}", "verwacht R3 Eisen getoetst")
C.check(len(K.zoek("vloeigrens materiaal norm bron spanning", k=2)) <= 2, "zoek geeft hoogstens k passages", "neem alleen de beste k")
C.check(K.zoek("xyzzy") == [], "geen treffer geeft een lege lijst", "laat passages met score 0 weg")

A = C.agent_module(HIER)
oordeel, _, aanroepen = A.beoordeel(model_naam="nep")
C.check(bool(aanroepen) and aanroepen[0]["tool"] == "zoek_kennis", "de agent haalt eerst de rubric op", "zoek_kennis moet werken")
verwacht = {"R1": "voldoet niet", "R2": "voldoet niet", "R3": "voldoet", "R4": "voldoet niet"}
C.check(A.FB.per_criterium(oordeel) == verwacht, f"oordeel per criterium: {A.FB.per_criterium(oordeel)}", f"verwacht {verwacht}")
C.check(all(p.get("bewijs") for o in oordeel["oordelen"] for p in o["punten"]), "elk punt heeft een bewijs", "zie feedback.FORMAAT")
C.einde(4, "je agent beoordeelt met de rubric uit de kennisbank, met bewijs per punt.")
