"""revisies.py - het geheugen van de ontwerpagent: revisies en wijzigingsverzoeken in de ontwerpmap (referentie; in
stap O5 bouw je verschil() en nieuwe() zelf).

  <ontwerpmap>/revisies/A.json, B.json, ...   elke revisie: datum, reden, ontwerp, berekening, verschil met de vorige
  <ontwerpmap>/opdracht_actueel.json           de opdracht na de verwerkte wijzigingsverzoeken
De map IS het geheugen: een agent die morgen verdergaat, leest hem en hoeft niets te onthouden.
"""
import datetime
import json
import string
from pathlib import Path

import asmodel as AM

WIJZIGINGEN = Path(__file__).resolve().parent / "wijzigingen"


def map_():
    m = AM.ontwerpmap() / "revisies"
    m.mkdir(parents=True, exist_ok=True)
    return m


def lijst():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(map_().glob("?.json"))]


def verschil(oud, nieuw):
    """Leesbare lijst van verschillen tussen twee parametersets (op segmentnaam)."""
    uit = []
    a = {s.get("naam", str(i)): s for i, s in enumerate(oud["segmenten"])}
    b = {s.get("naam", str(i)): s for i, s in enumerate(nieuw["segmenten"])}
    for naam in list(a) + [n for n in b if n not in a]:
        if naam not in b:
            uit.append(f"{naam}: vervallen")
        elif naam not in a:
            uit.append(f"{naam}: nieuw (Ø{b[naam]['diameter_mm']:g} × {b[naam]['lengte_mm']:g})")
        else:
            for k, teken in (("diameter_mm", "Ø"), ("lengte_mm", "lengte ")):
                if a[naam][k] != b[naam][k]:
                    uit.append(f"{naam}: {teken}{a[naam][k]:g} → {teken}{b[naam][k]:g}")
    sa = {(k["segment"], k["breedte_mm"], k["diepte_mm"], k["lengte_mm"]) for k in oud.get("spiebanen", [])}
    sb = {(k["segment"], k["breedte_mm"], k["diepte_mm"], k["lengte_mm"]) for k in nieuw.get("spiebanen", [])}
    if sa != sb:
        uit.append("spiebanen gewijzigd")
    if oud.get("afschuining_mm") != nieuw.get("afschuining_mm"):
        uit.append(f"afschuining: {oud.get('afschuining_mm')} → {nieuw.get('afschuining_mm')}")
    return uit


def nieuwe(p, reden, berekening=None, datum=None):
    """Leg een nieuwe revisie vast (volgende letter). Overschrijft nooit."""
    bestaand = lijst()
    letter = string.ascii_uppercase[len(bestaand)]
    pad = map_() / f"{letter}.json"
    if pad.exists():
        raise FileExistsError(f"revisie {letter} bestaat al")
    rev = {"revisie": letter, "datum": datum or datetime.date.today().isoformat(), "reden": reden, "ontwerp": p,
           "berekening": berekening, "verschil": verschil(bestaand[-1]["ontwerp"], p) if bestaand else ["eerste vastlegging"]}
    pad.write_text(json.dumps(rev, ensure_ascii=False, indent=1), encoding="utf-8")
    return rev


def wijzigingsverzoek(wid):
    f = WIJZIGINGEN / f"{wid}.json"
    if not f.exists():
        return None
    return json.loads(f.read_text(encoding="utf-8"))


def alle_wijzigingsverzoeken():
    return sorted(f.stem for f in WIJZIGINGEN.glob("WV-*.json"))


def pas_toe(opd, wv):
    """De opdracht met de wijzigingen uit een wijzigingsverzoek."""
    nieuw = json.loads(json.dumps(opd))
    for k, v in wv["wijzigingen"].items():
        if k == "componenten":
            for c in nieuw["componenten"]:
                if c["naam"] in v:
                    c.update(v[c["naam"]])
        else:
            nieuw[k] = v
    nieuw.setdefault("verwerkte_wijzigingen", []).append(wv["id"])
    return nieuw
