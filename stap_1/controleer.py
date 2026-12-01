"""controleer.py - werkt stap 1? Controleert mijn_agent.py (of met --uitwerking de uitwerking).

  python controleer.py
  python controleer.py --uitwerking
"""
import importlib.util
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
bestand = HIER / ("uitwerking/agent.py" if "--uitwerking" in sys.argv else "mijn_agent.py")
spec = importlib.util.spec_from_file_location("agent_onder_test", bestand)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
fouten = 0


def check(ok, tekst, hulp):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok else f"\n        -> {hulp}"))
    fouten += not ok


print(f"Stap 1: controle van {bestand.relative_to(HIER)}")
r = A.trekspanning(10000, 12)
check(isinstance(r, dict) and abs(r.get("spanning_MPa", 0) - 88.4) < 0.05, f"trekspanning(10000, 12) = {r}",
      "verwacht spanning_MPa 88.4. Gebruik A = math.pi * d_mm**2 / 4 (TODO 1)")
r = A.trekspanning(10000, 0)
check(isinstance(r, dict) and "fout" in r, "ongeldige invoer (d = 0) geeft een foutmelding",
      'geef {"fout": "..."} terug bij d_mm <= 0, zodat het model weet wat er mis is')

VRAAG = "Een ronde trekstang met een diameter van 12 mm wordt belast met 10 kN. Hoe groot is de trekspanning?"
antwoord, transcript, aanroepen = A.agent(VRAAG, model_naam="nep", toon=False)
check(len(aanroepen) == 1, f"de agent riep de tool {len(aanroepen)} keer aan (verwacht 1)",
      "voer de actie uit en voeg hem toe aan 'aanroepen' (TODO 3)")
check("Observation: {" in transcript, "jouw code schreef de waarneming in het transcript",
      "voeg 'Observation: ' + json.dumps(waarneming) toe aan het transcript (TODO 4)")
check("88,4" in antwoord, f"eindantwoord: {antwoord[:70]!r}", "het antwoord moet 88,4 MPa uit de tool bevatten")

# stopwoord: een model dat doorschrijft, mag zijn eigen 'Observation:' niet in het transcript krijgen
import model as M  # noqa: E402
oud = M.vraag
M.vraag = lambda s, t, stop=None, model=None: oud(s, t, stop=stop, model=model) if stop else (
    'Thought: x\nAction: {"tool": "trekspanning", "args": {"F_N": 10000, "d_mm": 12}}\nObservation: {"spanning_MPa": 69.4}\n'
    "Final Answer: 69,4 MPa")
A.model.vraag = M.vraag
antwoord, transcript, _ = A.agent(VRAAG, model_naam="nep", toon=False)
M.vraag = A.model.vraag = oud
check("69,4" not in antwoord, "de lus laat het model stoppen vóór 'Observation:'",
      "geef stop=['Observation:'] mee aan model.vraag (TODO 2); anders verzint het model de waarneming")

print("\nStap 1 werkt: je agent rekent met een tool en verzint geen waarnemingen." if not fouten
      else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
