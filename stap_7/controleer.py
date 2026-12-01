"""controleer.py - werkt stap 7? Controleert je Skill (skill/tcd-feedback, of met --uitwerking de uitwerking), het
harnasregister en de hook.

  python controleer.py
  python controleer.py --uitwerking
"""
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

SKILL = HIER / ("uitwerking/skill" if C.UITW else "skill") / "tcd-feedback"
C.kop(7, str(SKILL.relative_to(HIER)))
CF = C.laad("cf_onder_test", SKILL / "scripts" / "controleer_feedback.py")
goed = {"oordelen": [{"criterium": c, "oordeel": "voldoet", "punten": []} for c in ("R1", "R2", "R3", "R4")]}
C.check(CF.controleer(goed) == [], "een goede beoordeling geeft geen fouten", "controleer() mag niets melden bij een goed formaat")
fout = {"oordelen": [{"criterium": "R1", "oordeel": "voldoet niet", "punten": [{"sectie": "3", "bewijs": ""}]},
                     {"criterium": "R2", "oordeel": "misschien", "punten": []},
                     {"criterium": "R3", "oordeel": "voldoet niet", "punten": []}]}
f = " | ".join(CF.controleer(fout))
for stukje, wat in [("R4", "ontbrekend criterium R4"), ("bewijs", "punt zonder bewijs"), ("misschien", "ongeldig oordeel"),
                    ("R3", "'voldoet niet' zonder punten")]:
    C.check(stukje in f, f"meldt {wat}", f"TODO 1: controleer() moet dit melden (nu: {f or 'niets'})")
tekst = (SKILL / "SKILL.md").read_text(encoding="utf-8")
m = re.search(r"^description: (.*)$", tekst, re.M)
C.check(bool(m) and "TODO" not in m.group(1) and len(m.group(1)) > 60, "SKILL.md heeft een description die zegt wat en wanneer",
        "TODO 2: de agent kiest een Skill op basis van die ene zin; maak hem concreet")
C.check("TODO" not in tekst.split("## Routine en oordeel")[-1], "SKILL.md zegt wat routine is en wat jouw oordeel blijft", "TODO 3")
reg = json.loads((HIER / "harnas.json").read_text(encoding="utf-8"))
C.check(len(reg) >= 6 and all(h.get("verhelpt") and h.get("bewijs") for h in reg), f"harnasregister: {len(reg)} onderdelen met fout en bewijs",
        "elk onderdeel noemt welke fout het verhelpt en waar het bewijs staat")

A = C.agent_module(HIER)
_, info = A.beoordeel(model_naam="nep-slordig")
C.check(info["pogingen"] == 2 and info["formaatfouten"] == [], f"de hook keurt de slordige eerste poging af; na de herkansing in orde ({info['pogingen']} pogingen)",
        "de hook gebruikt controleer() uit je Skill")
_, info = A.beoordeel(model_naam="nep-slordig", uit=("hook op het uitvoerformaat",))
C.check(bool(info["formaatfouten"]), f"zonder hook blijven er {len(info['formaatfouten'])} formaatfouten over (ablatie)", "zonder hook mag niets het tegenhouden")
_, met = A.beoordeel(model_naam="nep-verzinner")
_, zonder = A.beoordeel(model_naam="nep-verzinner", uit=("verificateur",))
C.check(met["verzonnen_over"] == 0 and zonder["verzonnen_over"] == 1, "ablatie verificateur: met 0, zonder 1 verzonnen punt", "zie stap 6")
C.einde(7, "je werkwijze zit in een Skill, de hook bewaakt het formaat, en van elk harnasonderdeel kun je het effect meten.")
