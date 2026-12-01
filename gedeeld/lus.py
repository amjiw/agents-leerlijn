"""lus.py - de agentlus uit stap 1-3, als bouwsteen voor stap 4 en verder. Je hebt hem zelf gebouwd; hier staat
hij één keer, zodat elke volgende stap alleen zijn eigen laag toevoegt.

Nieuw ten opzichte van stap 3 is één haak: na_waarneming(tool, uitkomst) -> uitkomst. Daarmee kan een latere stap
elke tooluitkomst bekijken of aanpassen voordat het model hem ziet (stap 9: anonimiseren en verdachte tekst markeren).
"""
import json
import re

import model


def draai(systeem, vraag, tools, model_naam=None, max_stappen=15, toon=False, na_waarneming=None):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for _ in range(max_stappen):
        uit = model.vraag(systeem, transcript, stop=["Observation:"], model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip()[:400])
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        m = re.search(r"Action:\s*(\{.*\})", uit, re.S)
        if not m:
            waarneming = {"fout": "geen Action of Final Answer gevonden; volg het formaat"}
        else:
            try:
                actie = json.loads(m.group(1))
                naam = actie.get("tool")
                if naam not in tools:
                    waarneming = {"fout": f"onbekende tool '{naam}'. Kies uit: {', '.join(tools)}"}
                else:
                    waarneming = tools[naam](**actie.get("args", {}))
                    aanroepen.append(actie)
                    if na_waarneming:
                        waarneming = na_waarneming(naam, waarneming)
            except (ValueError, TypeError) as e:
                waarneming = {"fout": f"ongeldige actie: {e}"}
        regel = "Observation: " + json.dumps(waarneming, ensure_ascii=False)
        transcript += regel + "\n"
        if toon:
            print(regel[:300])
    return "geen antwoord binnen het maximum aantal stappen", transcript, aanroepen
