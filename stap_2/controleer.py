"""controleer.py - werkt stap 2? Controleert mijn_vergelijk.py (of met --uitwerking de uitwerking).

  python controleer.py
  python controleer.py --uitwerking
"""
import importlib.util
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
bestand = HIER / ("uitwerking/vergelijk.py" if "--uitwerking" in sys.argv else "mijn_vergelijk.py")
spec = importlib.util.spec_from_file_location("vergelijk_onder_test", bestand)
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
fouten = 0


def check(ok, tekst, hulp):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok else f"\n        -> {hulp}"))
    fouten += not ok


print(f"Stap 2: controle van {bestand.relative_to(HIER)}")
gevallen = [("de spanning is 88,4 MPa.", 88.4), ("sigma = 88.4 MPa", 88.4), ("eerst 69,4 MPa, gecorrigeerd: 88,4 MPa", 88.4),
            ("ongeveer 88 MPa", 88.0), ("ik weet het niet", None)]
for tekst, verwacht in gevallen:
    g = V.getal_uit(tekst)
    check(g == verwacht, f"getal_uit({tekst!r}) = {g}", f"verwacht {verwacht} (TODO 1: laatste getal vóór 'MPa', komma of punt)")
check(V.goed(88.4, 88.42) and V.goed(89.2, 88.42) and not V.goed(90.0, 88.42) and not V.goed(None, 88.42),
      "goed() gebruikt 1 % tolerantie", "TODO 2: abs(gevonden - ref) <= TOLERANTIE * ref, en None is nooit goed")
vragen = json.loads((HIER / "minitoets.json").read_text(encoding="utf-8"))
nep, gokker = V.toets("nep", vragen), V.toets("nep-gokker", vragen)
check(nep["score"] == 1.0 and nep["met_tool"] == 1.0, f"nep: score {nep['score']:.0%}, met tool {nep['met_tool']:.0%}",
      "het nepmodel met tool moet alle tien vragen goed hebben; controleer getal_uit en goed")
check(gokker["score"] == 0.0 and gokker["met_tool"] == 0.0, f"nep-gokker: score {gokker['score']:.0%}, met tool {gokker['met_tool']:.0%}",
      "de gokker verzint getallen met A = d^2: die mogen niet goed gerekend worden")
print("\nStap 2 werkt: je kunt modellen eerlijk vergelijken. Zet nu een echt model in de lijst (TODO 3)." if not fouten
      else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
