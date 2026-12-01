"""agent.py - stap 2: je agent uit stap 1 (de uitwerking; je mag ook je eigen mijn_agent.py uit stap 1 hierheen kopiëren).

  python agent.py                              nepmodel
  python agent.py --model claudecode           echt model (abonnement)

De lus:  model denkt en kiest een actie  ->  JOUW CODE voert de tool uit  ->  de uitkomst gaat als
'Observation:' terug naar het model  ->  ... tot het model 'Final Answer:' schrijft (of de stappen op zijn).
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
    """Trekspanning sigma = F / A met A = pi * d^2 / 4 (ronde staaf)."""
    if d_mm <= 0 or F_N < 0:
        return {"fout": "d_mm moet groter zijn dan 0 en F_N mag niet negatief zijn"}
    A = math.pi * d_mm ** 2 / 4
    return {"spanning_MPa": round(F_N / A, 1), "A_mm2": round(A, 1)}


TOOLS = {"trekspanning": trekspanning}


# ------------------------------------------------------------------ de lus
def agent(vraag, model_naam=None, max_stappen=6, toon=True):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for stap in range(max_stappen):
        # 1. het model denkt en kiest; het stopt vóór 'Observation:' zodat het die niet zelf verzint
        uit = model.vraag(SYSTEEM, transcript, stop=["Observation:"], model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip())
        # 2. klaar?
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        # 3. de actie uitlezen en de tool uitvoeren
        m = re.search(r"Action:\s*(\{.*\})", uit, re.S)
        if not m:
            waarneming = {"fout": "geen Action of Final Answer gevonden; volg het formaat"}
        else:
            try:
                actie = json.loads(m.group(1))
                tool = TOOLS[actie["tool"]]
                waarneming = tool(**actie.get("args", {}))
                aanroepen.append(actie)
            except (ValueError, KeyError, TypeError) as e:
                waarneming = {"fout": f"ongeldige actie: {e}"}
        # 4. de echte uitkomst terug naar het model
        regel = "Observation: " + json.dumps(waarneming, ensure_ascii=False)
        transcript += regel + "\n"
        if toon:
            print(regel)
    return "geen antwoord binnen het maximum aantal stappen", transcript, aanroepen


if __name__ == "__main__":
    VRAAG = ("In het TCD staat: een ronde trekstang met een diameter van 12 mm wordt belast met 10 kN; "
             "de student rekent 69,4 MPa. Klopt dat?")
    antwoord, _, aanroepen = agent(VRAAG)
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", len(aanroepen), "| gebruik:", model.GEBRUIK)
