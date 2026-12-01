"""geheugen.py - stap 5 (uitwerking): het geheugen van de feedback-agent, per student één JSON-bestand.

- episodisch: per versie van het TCD de beoordeling (wat er toen gebeurde);
- semantisch: de rubric en de richtlijn staan in de kennisbank (stap 4), niet in het geheugen;
- procedureel: de werkwijze staat in de systeemprompt (en straks in de Skill, stap 7).
Een punt zonder bewijs wordt niet bewaard: zo werkt een fout oordeel niet door in latere feedback.
"""
import datetime
import json
from pathlib import Path

MAP = Path(__file__).resolve().parents[1] / "geheugen"


def _pad(student):
    return MAP / f"{student}.json"


def laad(student):
    p = _pad(student)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"student": student, "versies": {}}


def bewaar(student, versie, oordeel, datum=None):
    """Bewaar de beoordeling van één versie. Punten zonder bewijs gaan niet mee (validatie)."""
    g = laad(student)
    schoon = []
    for o in oordeel.get("oordelen", []):
        punten = [p for p in o.get("punten", []) if str(p.get("bewijs", "")).strip()]
        schoon.append({**o, "punten": punten})
    g["versies"][versie] = {"datum": datum or datetime.date.today().isoformat(), "oordelen": schoon}
    MAP.mkdir(exist_ok=True)
    _pad(student).write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    return g


def _sleutels(oordelen):
    return {(o["criterium"], str(p.get("sectie"))) for o in oordelen for p in o.get("punten", [])}


def vergelijk(oud, nieuw):
    """Per punt (criterium, sectie): 'opgelost' als het niet meer terugkomt, 'niet opgelost' als het blijft,
    'nieuw' als het er eerst niet was."""
    a, b = _sleutels(oud.get("oordelen", [])), _sleutels(nieuw.get("oordelen", []))
    uit = [{"criterium": c, "sectie": s, "status": "opgelost"} for c, s in sorted(a - b)]
    uit += [{"criterium": c, "sectie": s, "status": "niet opgelost"} for c, s in sorted(a & b)]
    uit += [{"criterium": c, "sectie": s, "status": "nieuw"} for c, s in sorted(b - a)]
    return uit


def wis(student, bewaar_dagen=365, vandaag=None):
    """Verwijder versies ouder dan de bewaartermijn; verwijder het bestand als er niets overblijft."""
    vandaag = vandaag or datetime.date.today()
    g = laad(student)
    g["versies"] = {v: d for v, d in g["versies"].items()
                    if (vandaag - datetime.date.fromisoformat(d["datum"])).days <= bewaar_dagen}
    if g["versies"]:
        _pad(student).write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    elif _pad(student).exists():
        _pad(student).unlink()
    return g
