"""controleer.py - werkt stap 5? Controleert mijn_geheugen.py (of met --uitwerking de uitwerking) en de agent.

  python controleer.py
  python controleer.py --uitwerking
"""
import datetime
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

C.kop(5, "uitwerking/geheugen.py" if C.UITW else "mijn_geheugen.py")
G = C.laad("geheugen_onder_test", HIER / ("uitwerking/geheugen.py" if C.UITW else "mijn_geheugen.py"))
S = "_controle_student"
G.MAP = HIER / "geheugen_controle"
oordeel = {"oordelen": [{"criterium": "R1", "oordeel": "voldoet niet", "punten": [
    {"sectie": "3", "staat": "69,4", "moet": "88,4", "bewijs": "trekspanning: 88.4"},
    {"sectie": "5", "staat": "x", "moet": "y", "bewijs": ""}]}]}
G.bewaar(S, "0.1", oordeel, datum="2026-01-10")
g = G.laad(S)
punten = g["versies"]["0.1"]["oordelen"][0]["punten"]
C.check(len(punten) == 1 and punten[0]["sectie"] == "3", f"bewaard: {len(punten)} punt(en) (verwacht 1: het punt zonder bewijs niet)",
        "TODO 1: laat punten zonder bewijs weg")
oud = {"oordelen": [{"criterium": "R1", "punten": [{"sectie": "3"}]}, {"criterium": "R2", "punten": [{"sectie": "4"}]}]}
nieuw = {"oordelen": [{"criterium": "R2", "punten": [{"sectie": "4"}]}, {"criterium": "R3", "punten": [{"sectie": "5"}]}]}
v = {(x["criterium"], x["sectie"]): x["status"] for x in G.vergelijk(oud, nieuw)}
C.check(v == {("R1", "3"): "opgelost", ("R2", "4"): "niet opgelost", ("R3", "5"): "nieuw"}, f"vergelijk: {v}",
        "TODO 2: opgelost = a - b, niet opgelost = a & b, nieuw = b - a")
G.bewaar(S, "1.0", oordeel, datum="2026-11-01")
g = G.wis(S, bewaar_dagen=90, vandaag=datetime.date(2026, 12, 1))
C.check(list(G.laad(S)["versies"]) == ["1.0"], f"wis met bewaartermijn 90 dagen: over {list(G.laad(S)['versies'])}",
        "TODO 3: versie 0.1 (januari) is ouder dan 90 dagen en moet weg")
G.wis(S, bewaar_dagen=-1)
C.check(not (G.MAP / f"{S}.json").exists(), "zonder versies wordt het bestand verwijderd", "TODO 3: unlink als er niets overblijft")

A = C.agent_module(HIER)
A.geheugen.MAP = HIER / "geheugen_controle"
A.geheugen.wis(S, bewaar_dagen=-1)
A.beoordeel(HIER.parent / "materiaal" / "tcd_ophangoog.md", S, "0.1", "nep")
_, verschil = A.beoordeel(HIER.parent / "materiaal" / "tcd_ophangoog_v1.md", S, "1.0", "nep")
v = {(x["criterium"], x["sectie"]): x["status"] for x in verschil}
C.check(v.get(("R1", "3")) == "opgelost" and v.get(("R2", "4")) == "niet opgelost",
        f"versie 1.0: R1 sectie 3 {v.get(('R1', '3'))}, R2 sectie 4 {v.get(('R2', '4'))}", "verwacht: R1 opgelost, R2 niet opgelost")
A.geheugen.wis(S, bewaar_dagen=-1)
try:
    (HIER / "geheugen_controle").rmdir()
except OSError:
    pass
C.einde(5, "je agent onthoudt per student wat hij zei, ziet wat is opgevolgd en vergeet op tijd.")
