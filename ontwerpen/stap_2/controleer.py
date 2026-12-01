"""controleer.py - werkt stap O2? Controleert mijn_vergelijk.py (of met --uitwerking de uitwerking).

  python controleer.py
  python controleer.py --uitwerking
"""
import copy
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


print(f"Stap O2: controle van {bestand.relative_to(HIER)}")
vragen = json.loads((HIER / "ontwerpvragen.json").read_text(encoding="utf-8"))
ref = vragen[0]["verwacht"]
tekst = json.dumps(ref)
check(V.lees_json(tekst) == ref, "lees_json leest kale JSON", "json.loads op het stuk van '{' tot '}' (TODO 1)")
check(V.lees_json("Hier is de parameterset:\n```json\n" + tekst + "\n```\nSucces!") == ref,
      "lees_json leest JSON met tekst en ```json eromheen", "zoek met re.search(r'\\{.*\\}', antwoord, re.S)")
check(V.lees_json("Sorry, dat weet ik niet.") is None and V.lees_json("{kapot: ]") is None,
      "lees_json geeft None bij geen of kapotte JSON", "vang de ValueError van json.loads af en geef None terug")

check(V.fouten_in(ref) == [], "fouten_in: het voorbeeldontwerp heeft geen fouten", "begin met AM.fouten(p) (TODO 2)")
zonder_naam = copy.deepcopy(ref)
zonder_naam["segmenten"][2]["naam"] = ""
check(any("naam" in f for f in V.fouten_in(zonder_naam)), "fouten_in: een segment zonder naam geeft een fout",
      "controleer bij elk segment of 'naam' een niet-lege tekst is")
negatief = copy.deepcopy(ref)
negatief["segmenten"][0]["diameter_mm"] = -30
check(bool(V.fouten_in(negatief)), "fouten_in: een negatieve diameter geeft een fout (via AM.fouten)", "roep AM.fouten(p) aan")

check(V.goed(ref, ref), "goed: dezelfde as is goed", "vergelijk segmenten, spiebanen en afschuining (TODO 3)")
bijna = copy.deepcopy(ref)
bijna["segmenten"][0]["lengte_mm"] += 0.004
bijna["segmenten"][1]["naam"] = "Schouder"
check(V.goed(bijna, ref), "goed: 0,004 mm verschil en een hoofdletter mogen", "gebruik abs(a - b) <= 0.01 en .lower()")
omgekeerd = copy.deepcopy(ref)
omgekeerd["segmenten"] = omgekeerd["segmenten"][::-1]
check(not V.goed(omgekeerd, ref), "goed: segmenten in omgekeerde volgorde zijn fout", "vergelijk de segmenten in volgorde")
verschoven = copy.deepcopy(ref)
verschoven["spiebanen"][0]["segment"] += 1
check(not V.goed(verschoven, ref), "goed: een spiebaan op het verkeerde segment is fout", "vergelijk ook het segmentnummer van elke spiebaan")

nep, gokker = V.toets("nep", vragen), V.toets("nep-gokker", vragen)
check(nep["geldig"] == 1 and nep["goed"] == 1, f"nepmodel: geldig {nep['geldig']:.0%}, goed {nep['goed']:.0%} (verwacht 100 %)",
      "het nepmodel zet alles goed om; zoek de fout in lees_json, fouten_in of goed")
check(gokker["goed"] < gokker["geldig"] < 1, f"nep-gokker: geldig {gokker['geldig']:.0%}, goed {gokker['goed']:.0%}",
      "een geldige as is nog niet de goede as: goed moet lager uitkomen dan geldig")

print("\nStap O2 werkt: je meet of een model een omschrijving foutloos omzet, en je weet dat geldig nog niet goed is."
      if not fouten else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
