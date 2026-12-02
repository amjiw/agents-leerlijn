"""mijn_agent.py - stap 1: jouw eerste agent. Vul de vier TODO's in en draai daarna  python controleer.py

  python mijn_agent.py                     probeer je agent met het nepmodel
  python mijn_agent.py --model claudecode  probeer je agent met een echt model

Kom je er niet uit? Kijk in uitwerking/agent.py, of laat je coding-agent één TODO tegelijk invullen en
leg daarna zelf uit wat de regel doet (werkwijze B, zie README).
"""
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gedeeld"))
import model  # noqa: E402

SYSTEEM = """Je controleert sterkteberekeningen in een technisch constructiedossier (TCD).
Je rekent NOOIT zelf: elk getal haal je met een tool.

Tools:
- trekspanning(F_N, d_mm): trekspanning in MPa van een ronde staaf met kracht F_N (newton) en diameter d_mm.

Antwoord altijd in dit formaat, één stap per keer:
Thought: wat je nu gaat doen
Action: {"tool": "<naam>", "args": {...}}
Daarna stop je. Het systeem zet de uitkomst terug als
Observation: {...}
Als je genoeg weet, schrijf je:
Thought: ...
Final Answer: je antwoord, met het getal uit de tool."""


# ------------------------------------------------------------------ de tool: hier rekent de CODE
def trekspanning(F_N, d_mm):
    """Trekspanning sigma = F / A van een ronde staaf. Geef een dict terug: {"spanning_MPa": ..., "A_mm2": ...}.
    Bij ongeldige invoer (d_mm <= 0 of F_N < 0): {"fout": "<uitleg voor het model>"}."""
    # TODO 1: reken A en sigma uit (rond af op 1 decimaal) en geef de dict terug. Let op: A van een cirkel!
    return {"fout": "TODO 1: trekspanning is nog niet gemaakt"}


TOOLS = {"trekspanning": trekspanning}


# ------------------------------------------------------------------ de lus
def agent(vraag, model_naam=None, max_stappen=6, toon=True):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for stap in range(max_stappen):
        # TODO 2: laat het model stoppen vóór 'Observation:' (anders verzint het de waarneming zelf).
        #         Tip: model.vraag heeft een parameter stop=[...]
        uit = model.vraag(SYSTEEM, transcript, model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip())
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        # TODO 3: zoek de regel 'Action: {...}', lees de JSON (json.loads), zoek de tool op in TOOLS en voer hem
        #         uit met de args. Zet de uitkomst in 'waarneming' en voeg de actie toe aan 'aanroepen'.
        #         Gaat er iets mis (geen Action, onbekende tool, foute JSON)? Zet dan een {"fout": ...} in
        #         'waarneming', zodat het model zich kan herstellen.
        waarneming = {"fout": "TODO 3: de actie wordt nog niet uitgevoerd"}
        # TODO 4: zet de waarneming als regel 'Observation: {...}' (json.dumps) achter het transcript.
        if toon:
            print("Observation:", waarneming)
    return "geen antwoord binnen het maximum aantal stappen", transcript, aanroepen


if __name__ == "__main__":
    VRAAG = ("In het TCD staat: een ronde trekstang met een diameter van 12 mm wordt belast met 10 kN; "
             "de student rekent 69,4 MPa. Klopt dat?")
    antwoord, _, aanroepen = agent(VRAAG)
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", len(aanroepen), "| gebruik:", model.GEBRUIK)
