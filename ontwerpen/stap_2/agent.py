"""agent.py - stap O2: de parameter-agent. Eén modelaanroep: een omschrijving van een as wordt een parameterset (JSON)
die het CAD-gedeelte (kern/asmodel.py) direct kan bouwen. Dit bestand hoef je niet te veranderen.

  python agent.py                         zet vraag 1 om met het nepmodel
  python agent.py --model claudecode      met een echt model
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import model  # noqa: E402

SYSTEEM = """Je zet de omschrijving van een getrapte as om in een PARAMETERSET (JSON) voor een CAD-programma.
Schema:
{"segmenten": [{"naam": "<naam uit de omschrijving>", "lengte_mm": <getal>, "diameter_mm": <getal>}, ...],
 "spiebanen": [{"segment": <index van het segment, 0 = meest linkse>, "breedte_mm": <getal>, "diepte_mm": <getal>, "lengte_mm": <getal>}, ...],
 "afschuining_mm": <getal>}
Regels:
- Segmenten altijd van LINKS naar RECHTS, ook als de omschrijving een andere volgorde gebruikt.
- Neem namen en getallen letterlijk over; reken niets uit en verzin niets.
- Getallen als JSON-getal (30 of 22.5), zonder eenheid.
- Antwoord met alleen de JSON."""


def parameterset(vraag, model_naam=None):
    """Geeft de tekst van het model terug (nog niet gecontroleerd)."""
    return model.vraag(SYSTEEM, vraag, model=model_naam)


if __name__ == "__main__":
    vragen = json.loads((HIER / "ontwerpvragen.json").read_text(encoding="utf-8"))
    print(vragen[0]["vraag"], "\n")
    print(parameterset(vragen[0]["vraag"], model.kies_model()))
