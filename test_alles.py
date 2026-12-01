"""test_alles.py - voor beheer (beide sporen): alle uitwerkingen slagen, en alle startbestanden falen (met tips) tot je ze invult.

  python test_alles.py
"""
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
GEVALLEN = [("stap_0", ["controleer_omgeving.py"], 0), ("stap_1", ["controleer.py", "--uitwerking"], 0),
            ("stap_1", ["controleer.py"], 1), ("stap_2", ["controleer.py", "--uitwerking"], 0),
            ("stap_2", ["controleer.py"], 1), ("stap_3", ["controleer.py", "--uitwerking"], 0),
            ("stap_3", ["controleer.py"], 1)] + [(f"stap_{n}", a, e) for n in range(4, 11) for a, e in ((["controleer.py", "--uitwerking"], 0), (["controleer.py"], 1))]
GEVALLEN += [("ontwerpen/stap_0", ["controleer_omgeving.py"], 0)] + [
    (f"ontwerpen/stap_{n}", a, e) for n in range(1, 11) for a, e in ((["controleer.py", "--uitwerking"], 0), (["controleer.py"], 1))]
fout = 0
for map_, args, verwacht in GEVALLEN:
    r = subprocess.run([sys.executable] + args, cwd=HIER / map_, capture_output=True, text=True, encoding="utf-8",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8", "LEERLIJN_MODEL": "nep"})
    ok = r.returncode == verwacht
    fout += not ok
    print(("OK   " if ok else "FOUT ") + f"{map_}/{' '.join(args)}: exitcode {r.returncode} (verwacht {verwacht})")
    if not ok:
        print(r.stdout[-800:], r.stderr[-800:])
print(f"\n{len(GEVALLEN) - fout}/{len(GEVALLEN)} ok")
sys.exit(1 if fout else 0)
