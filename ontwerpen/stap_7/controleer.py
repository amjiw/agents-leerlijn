"""controleer.py - werkt stap O7? Controleert skill/as-tekening/scripts/controleer_tekening.py (of met --uitwerking de
uitwerking), de hook in de agent, de hookmodus voor Claude Code en de ablatie.

  python controleer.py
  python controleer.py --uitwerking
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o7_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import controle as C  # noqa: E402

C.kop("O7", "uitwerking/skill/.../controleer_tekening.py" if C.UITW else "skill/as-tekening/scripts/controleer_tekening.py")
A = C.agent_module(HIER)
TC, AM, TCD = A.TC, A.AM, A.TCD
map_ = AM.ontwerpmap()
p = AM.standaard_as()
TCD.bewaar_ontwerp(p, 23.4)
r = {x["regel"]: x for x in TC.controleer(map_)}
C.check(all(x["ok"] for x in r.values()), "een goede tekening: T1-T4 goed", f"kreeg {TC.samenvatting(list(r.values()))}")
svg = (map_ / "tekening.svg").read_text(encoding="utf-8")
(map_ / "tekening.svg").write_text(svg.replace(">Ø34<", ">Ø 34<"), encoding="utf-8")
fouten = TC.regel_maten((map_ / "tekening.svg").read_text(encoding="utf-8"), p)
C.check(any("Ø34" in f for f in fouten), f"een ontbrekende diametermaat wordt gevonden: {fouten}", "zoek f'Ø{_nl(d)}' in de teksten (TODO 1)")
TCD.bewaar_ontwerp(p, 23.4, schaal="2:1")
fouten = TC.regel_kader((map_ / "tekening.svg").read_text(encoding="utf-8"), p)
C.check(bool(fouten) and "buiten het tekenkader" in fouten[0], f"schaal 2:1 valt buiten het kader: {fouten}", "tel coördinaten buiten KADER (TODO 2)")
TCD.bewaar_ontwerp(p, 23.4, schaal="1:2")
C.check(TC.regel_kader((map_ / "tekening.svg").read_text(encoding="utf-8"), p) == [], "schaal 1:2 past binnen het kader",
        "geef een lege lijst als alles binnen het kader ligt")

# hookmodus zoals Claude Code hem aanroept
TCD.bewaar_ontwerp(p, 23.4, tekeningnr="", schaal="2:1")
script = A.SKILL / "scripts" / "controleer_tekening.py"
inv = json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(map_ / "tekening.svg")}})
h = subprocess.run([sys.executable, str(script), "--hook"], input=inv, capture_output=True, text=True, encoding="utf-8")
C.check(h.returncode == 2 and "T1" in h.stderr, f"hookmodus: exitcode {h.returncode}, melding op stderr", "--hook: exit 2 met de melding als de tekening afgekeurd is")
h = subprocess.run([sys.executable, str(script), "--hook"], input=json.dumps({"tool_input": {"file_path": "x.py"}}),
                   capture_output=True, text=True, encoding="utf-8")
C.check(h.returncode == 0, "hookmodus negeert andere bestanden", "alleen ingrijpen bij tekening.svg")

_, _, logboek = A.agent("nep-slordig")
C.check([n for n, _, _ in logboek].count("maak_tekening") == 2 and all(x["ok"] for x in A.eindoordeel()),
        "met de hook herstelt de slordige agent zijn tekening (2 pogingen, eindtekening goed)", "de hook moet de afkeuring als fout teruggeven")
abl = {a["variant"]: a for a in A.ablatie()}
C.check(abl["alles aan"]["fouten"] == 0 and abl["zonder hook (H6)"]["fouten"] >= 2,
        f"ablatie: met hook {abl['alles aan']['fouten']} fouten, zonder hook {abl['zonder hook (H6)']['fouten']}", "zie ablatie() in agent.py")
pad = A.schrijf_tcd(list(abl.values()))
tekst = pad.read_text(encoding="utf-8") if pad else ""
C.check("7. Tekeningcontrole" in tekst and "Harnasregister" in tekst and "Ablatie" in tekst, "het TCD heeft hoofdstuk 7 met harnasregister en ablatie",
        "schrijf_tcd(abl)")
C.einde("O7", "de tekenregels zijn een Skill, een hook houdt foute tekeningen tegen, en je meet wat elk harnasonderdeel doet.")
