"""controleer.py - werkt stap O1? Controleert mijn_agent.py (of met --uitwerking de uitwerking).

  python controleer.py
  python controleer.py --uitwerking
"""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o1_")        # de controle raakt jouw ontwerpmap niet aan
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import rekenen as RK  # noqa: E402

bestand = HIER / ("uitwerking/agent.py" if "--uitwerking" in sys.argv else "mijn_agent.py")
spec = importlib.util.spec_from_file_location("agent_onder_test", bestand)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
fouten = 0


def check(ok, tekst, hulp):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok else f"\n        -> {hulp}"))
    fouten += not ok


print(f"Stap O1: controle van {bestand.relative_to(HIER)}")
r = A.minimale_asdiameter(1.1, 40, 150, 50, 275, 430, 2)
ref = RK.asberekening(1.1, 40, 150, 50, 275, 430, 2)            # onafhankelijke referentie uit kern/rekenen.py
check(isinstance(r, dict) and abs(r.get("Mb_Nm", 0) - ref["Mb_Nm"]) < 0.15, f"Mb = {r.get('Mb_Nm')} N·m (verwacht {ref['Mb_Nm']})",
      "Mb = RA * a / 1000 met RA = F * (L - a) / L (TODO 1)")
check(isinstance(r, dict) and abs(r.get("Mv_Nm", 0) - ref["Mv_Nm"]) < 0.15, f"Mv = {r.get('Mv_Nm')} N·m (verwacht {ref['Mv_Nm']})",
      "Mv = sqrt(Mb**2 + 0.75 * T**2)")
d = r.get("d_min_mm", 0) if isinstance(r, dict) else 0
check(abs(d - ref["d_min_mm"]) < 0.15, f"d_min = {d} mm (verwacht {ref['d_min_mm']})",
      "d = (32 * Mv * 1000 * S / (pi * Re)) ** (1/3). Kreeg je ongeveer een tiende? Dan vergat je N·m -> N·mm (maal 1000)")
r2 = A.minimale_asdiameter(1.1, 40, 150, 300, 275, 430, 2)
check(isinstance(r2, dict) and "fout" in r2, "a groter dan L geeft een foutmelding", "de invoercontrole staat al in de tool; laat hem staan")

VRAAG = A.vraag_uit_opdracht()
antwoord, transcript, aanroepen = A.agent(VRAAG, model_naam="nep", toon=False)
check(len(aanroepen) == 1, f"de agent riep de tool {len(aanroepen)} keer aan (verwacht 1)",
      "voer de actie uit en voeg (actie, uitkomst) toe aan 'aanroepen' (TODO 3)")
check("Observation: {" in transcript, "jouw code schreef de waarneming in het transcript",
      "voeg 'Observation: ' + json.dumps(waarneming) toe aan het transcript (TODO 4)")
check("23,4" in antwoord, f"eindantwoord: {antwoord[:80]!r}", "het antwoord moet 23,4 mm uit de tool bevatten")

# stopwoord: een model dat doorschrijft, mag zijn eigen 'Observation:' niet in het transcript krijgen
import model as M  # noqa: E402
oud = M.vraag
M.vraag = lambda s, t, stop=None, model=None: oud(s, t, stop=stop, model=model) if stop else (
    'Thought: x\nAction: {"tool": "minimale_asdiameter", "args": {"P_kW": 1.1, "n_omw_min": 40, "kettingwiel_d_mm": 150, '
    '"a_mm": 50, "L_mm": 275, "Re_MPa": 430, "veiligheid": 2}}\nObservation: {"d_min_mm": 2.3}\nFinal Answer: 2,3 mm')
A.model.vraag = M.vraag
antwoord, transcript, _ = A.agent(VRAAG, model_naam="nep", toon=False)
M.vraag = A.model.vraag = oud
check("2,3" not in antwoord, "de lus laat het model stoppen vóór 'Observation:'",
      "geef stop=['Observation:'] mee aan model.vraag (TODO 2); anders verzint het model de waarneming")

# het TCD groeit: hoofdstuk 1 en 2 met de getallen uit de tool
_, _, aanroepen = A.agent(VRAAG, model_naam="nep", toon=False)
pad = A.schrijf_tcd(aanroepen) if aanroepen else None
tekst = pad.read_text(encoding="utf-8") if pad else ""
check("23,4 mm" in tekst and "1. Opdracht en eisen" in tekst, "het TCD heeft hoofdstuk 1 en 2 (met 23,4 mm uit de tool)",
      "schrijf_tcd gebruikt de uitkomst van de tool; die moet in 'aanroepen' staan als (actie, uitkomst)")

print("\nStap O1 werkt: je agent rekent met een tool, verzint geen waarnemingen en vult het TCD." if not fouten
      else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
