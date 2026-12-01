"""controleer.py - werkt stap 8? Controleert mijn_evaluatie.py (of met --uitwerking de uitwerking) en de evaluatie.

  python controleer.py
  python controleer.py --uitwerking
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

C.kop(8, "uitwerking/evaluatie.py" if C.UITW else "mijn_evaluatie.py")
E = C.laad("evaluatie_onder_test", HIER / ("uitwerking/evaluatie.py" if C.UITW else "mijn_evaluatie.py"))
v = E.vergelijk({"R1": "voldoet", "R2": "voldoet niet", "R3": "voldoet"}, {"R1": "voldoet niet", "R2": "voldoet", "R3": "voldoet"})
C.check(v == {"R1": "gemist", "R2": "vals alarm", "R3": "goed"}, f"vergelijk: {v}", "TODO 1: verwacht R1 gemist, R2 vals alarm, R3 goed")
s = E.samenvatting([{"tcd": "a", "uitslag": {"R1": "gemist", "R2": "goed"}, "tools": 0},
                    {"tcd": "b", "uitslag": {"R1": "gemist", "R2": "vals alarm"}, "tools": 0},
                    {"tcd": "c", "uitslag": {"R1": "goed", "R2": "goed"}, "tools": 11}])
C.check(s["faalwijzen"] == {"gemist R1": 2, "vals alarm R2": 1}, f"faalwijzen: {s['faalwijzen']}", "TODO 2: Counter van 'gemist R1', 'vals alarm R2', ...")
C.check(s["kortste_pad"] == 11, f"kortste pad over geslaagde runs: {s['kortste_pad']} toolaanroepen", "samenvatting() telt dit al")

sys.argv = [sys.argv[0]] + (["--uitwerking"] if C.UITW else [])
EV = C.laad("evalueer", HIER / "evalueer.py")
met, _ = EV.evalueer("nep", True)
kaal, _ = EV.evalueer("nep-gokker", False)
verz, _ = EV.evalueer("nep-verzinner", False)
C.check(met["overeenstemming"] == 1.0 and E.mag_concept_schrijven(met), f"agent met harnas: {met['overeenstemming']:.0%}, mag concept schrijven",
        "de agent met harnas hoort alle 32 oordelen goed te hebben")
C.check(kaal["gemist"] == 11 and not E.mag_concept_schrijven(kaal), f"kale agent: {kaal['gemist']} gemiste fouten", "de kale agent zegt overal 'voldoet'")
C.check(verz["vals_alarm"] == 6, f"verzinner zonder verificateur: {verz['vals_alarm']} keer vals alarm", "het verzonnen R2-punt geeft vals alarm waar R2 klopt")
C.einde(8, "je weet hoe goed je agent is, welke fouten hij maakt, en wat het harnas oplevert.")
