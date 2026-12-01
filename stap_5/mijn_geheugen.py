"""mijn_geheugen.py - stap 5: het geheugen van je feedback-agent, per student één JSON-bestand in de map geheugen/.
Vul TODO 1 tot en met 3 in; draai daarna  python controleer.py

- episodisch: per versie van het TCD de beoordeling (wat er toen gebeurde);
- semantisch: de rubric en de richtlijn staan in de kennisbank (stap 4), niet in het geheugen;
- procedureel: de werkwijze staat in de systeemprompt (en straks in de Skill, stap 7).
"""
import datetime
import json
from pathlib import Path

MAP = Path(__file__).resolve().parent / "geheugen"


def _pad(student):
    return MAP / f"{student}.json"


def laad(student):
    p = _pad(student)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"student": student, "versies": {}}


def bewaar(student, versie, oordeel, datum=None):
    """Bewaar de beoordeling van één versie onder g["versies"][versie] = {"datum": ..., "oordelen": [...]}."""
    g = laad(student)
    # TODO 1: neem de oordelen over, maar laat punten zonder bewijs weg (een leeg of ontbrekend "bewijs").
    #         Zo werkt een fout of onbewezen oordeel niet door in latere feedback.
    schoon = oordeel.get("oordelen", [])
    g["versies"][versie] = {"datum": datum or datetime.date.today().isoformat(), "oordelen": schoon}
    MAP.mkdir(exist_ok=True)
    _pad(student).write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    return g


def _sleutels(oordelen):
    """Elk punt als (criterium, sectie), bijv. ("R1", "3")."""
    return {(o["criterium"], str(p.get("sectie"))) for o in oordelen for p in o.get("punten", [])}


def vergelijk(oud, nieuw):
    """Een lijst {"criterium", "sectie", "status"} met status 'opgelost', 'niet opgelost' of 'nieuw'."""
    a, b = _sleutels(oud.get("oordelen", [])), _sleutels(nieuw.get("oordelen", []))
    # TODO 2: opgelost = in a maar niet in b; niet opgelost = in a en in b; nieuw = in b maar niet in a.
    #         Tip: verzamelingen kennen a - b en a & b. Sorteer elke groep, zodat de uitkomst vast ligt.
    return []


def wis(student, bewaar_dagen=365, vandaag=None):
    """Verwijder versies ouder dan de bewaartermijn; verwijder het bestand als er niets overblijft."""
    vandaag = vandaag or datetime.date.today()
    g = laad(student)
    # TODO 3: houd alleen versies waarvan (vandaag - datum).days <= bewaar_dagen.
    #         Tip: datetime.date.fromisoformat(d["datum"]). Schrijf het bestand terug, of verwijder het (unlink) als
    #         er geen versies over zijn.
    return g
