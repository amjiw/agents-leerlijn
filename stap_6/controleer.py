"""controleer.py - werkt stap 6? Controleert mijn_verificatie.py (of met --uitwerking de uitwerking) en de agent.

  python controleer.py
  python controleer.py --uitwerking
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

C.kop(6, "uitwerking/verificatie.py" if C.UITW else "mijn_verificatie.py")
V = C.laad("verificatie_onder_test", HIER / ("uitwerking/verificatie.py" if C.UITW else "mijn_verificatie.py"))
g = V.getallen("staat 69,4 MPa, moet 88.4 MPa bij R1, eis E2 en S235JR")
C.check(g == {69.4, 88.4}, f"getallen(...) = {g}", "TODO 1: verwacht {69.4, 88.4}; codes als R1, E2, S235JR tellen niet")
transcript = 'Observation: {"spanning_MPa": 88.4}\nObservation: {"tekst": "sigma = 69,4 MPa"}\n'
C.check(V.verifieer_punt({"staat": "69,4 MPa", "moet": "88,4 MPa"}, transcript)[0], "een punt met getallen uit de waarnemingen blijft",
        "TODO 2: 69,4 en 88,4 staan allebei in een Observation")
ok, reden = V.verifieer_punt({"staat": "69,4 MPa", "moet": "250 MPa"}, transcript)
C.check(not ok and "250" in reden, f"een verzonnen getal wordt afgewezen ({reden or 'niet afgewezen'})", "TODO 2: 250 staat in geen enkele Observation")

A = C.agent_module(HIER)
concept, schoon, afgewezen, _ = A.beoordeel_en_verifieer(model_naam="nep-verzinner")
r2 = lambda o: next(x for x in o["oordelen"] if x["criterium"] == "R2")
C.check(len(r2(concept)["punten"]) == 2 and len(r2(schoon)["punten"]) == 1 and len(afgewezen) == 1,
        f"nep-verzinner: {len(afgewezen)} punt geschrapt, R2 houdt {len(r2(schoon)['punten'])} echt punt over",
        "het verzonnen punt (250 MPa) moet eruit, het echte (235 MPa) moet blijven")
_, _, afgewezen, _ = A.beoordeel_en_verifieer(model_naam="nep")
C.check(afgewezen == [], "bij een eerlijke beoordelaar schrapt de verificateur niets", "de verificateur mag geen echte punten schrappen")
C.check(V.poort(schoon, beslis=lambda _: "n") == "afgewezen" and V.poort(schoon, beslis=lambda _: "j") == "goedgekeurd",
        "de docentpoort: alleen met 'j' gaat er iets naar de student", "poort() is al klaar")
C.einde(6, "verzonnen punten komen niet meer bij de docent, en zonder akkoord gaat er niets naar de student.")
