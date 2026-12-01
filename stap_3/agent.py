"""agent.py - stap 3: je agent met een gereedschapskist. De lus is dezelfde als in stap 1 en 2; nieuw is dat de
tools uit een eigen module komen en dat de systeemprompt de toollijst automatisch uit de docstrings opbouwt.

  python agent.py                          feedback op het voorbeeld-TCD, met jouw mijn_tools.py en het nepmodel
  python agent.py --uitwerking             met de tools uit de uitwerking
  python agent.py --model claudecode       met een echt model
"""
import inspect
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import model  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import tools  # noqa: E402
else:
    import mijn_tools as tools  # noqa: E402

TOOLS = tools.TOOLS


def toollijst():
    """Elke tool als één regel: naam(parameters): eerste alinea van de docstring. Dit is wat het model ziet."""
    regels = []
    for naam, f in TOOLS.items():
        uitleg = " ".join((inspect.getdoc(f) or "").split("\n\n")[0].split())
        regels.append(f"- {naam}{inspect.signature(f)}: {uitleg}".replace(" -> dict", ""))
    return "\n".join(regels)


SYSTEEM = f"""Je geeft feedback op de berekeningen in een technisch constructiedossier (TCD) van een student.
Je rekent NOOIT zelf en je neemt geen getallen uit je geheugen: elk getal en elke materiaalwaarde haal je met
een tool. Lees eerst de secties die je nodig hebt. De docent beslist; jij levert een concept.

Tools:
{toollijst()}

Antwoord altijd in dit formaat, één stap per keer:
Thought: wat je nu gaat doen
Action: {{"tool": "<naam>", "args": {{...}}}}
Daarna stop je. Het systeem zet de uitkomst terug als
Observation: {{...}}
Als je alles hebt nagerekend, schrijf je:
Thought: ...
Final Answer: genummerde feedbackpunten met sectie, wat er staat, wat het moet zijn (getal uit de tool) en waarom."""


def agent(vraag, model_naam=None, max_stappen=12, toon=True):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for _ in range(max_stappen):
        uit = model.vraag(SYSTEEM, transcript, stop=["Observation:"], model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip())
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        m = re.search(r"Action:\s*(\{.*\})", uit, re.S)
        if not m:
            waarneming = {"fout": "geen Action of Final Answer gevonden; volg het formaat"}
        else:
            try:
                actie = json.loads(m.group(1))
                if actie.get("tool") not in TOOLS:
                    waarneming = {"fout": f"onbekende tool '{actie.get('tool')}'. Kies uit: {', '.join(TOOLS)}"}
                else:
                    waarneming = TOOLS[actie["tool"]](**actie.get("args", {}))
                    aanroepen.append(actie)
            except (ValueError, TypeError) as e:
                waarneming = {"fout": f"ongeldige actie: {e}"}
        regel = "Observation: " + json.dumps(waarneming, ensure_ascii=False)
        transcript += regel + "\n"
        if toon:
            print(regel if len(regel) < 300 else regel[:300] + " ...")
    return "geen antwoord binnen het maximum aantal stappen", transcript, aanroepen


VRAAG = ("Geef feedback op de berekeningen in het TCD van de ophanging (secties 3, 4 en 5): reken elk getal na "
         "en controleer de materiaalwaarden.")

if __name__ == "__main__":
    print("Tools die het model ziet:\n" + toollijst() + "\n")
    antwoord, _, aanroepen = agent(VRAAG)
    print("\n=== Feedback (concept) ===\n" + antwoord)
    print(f"\nToolaanroepen: {len(aanroepen)} | gebruik: {model.GEBRUIK}")
