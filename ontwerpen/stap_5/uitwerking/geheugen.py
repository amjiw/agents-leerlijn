"""geheugen.py - UITWERKING van stap O5 (vergelijk met je eigen mijn_geheugen.py).

Het geheugen is de ontwerpmap zelf: revisies (A, B, ...) en de actuele opdracht. Een agent die morgen verdergaat,
leest die map; hij hoeft niets te onthouden. Een revisie wordt nooit overschreven.
"""
import datetime
import json
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kern"))
import asmodel as AM  # noqa: E402
import ontwerptools as OT  # noqa: E402
import revisies as RV  # noqa: E402


def verschil(oud, nieuw):
    """Leesbare lijst van verschillen tussen twee parametersets, per segmentnaam, bijvoorbeeld
    ["koppelingstap: Ø25 → Ø28", "tussenstuk: lengte 190 → 180", "spiebanen gewijzigd"]."""
    uit = []
    a = {s["naam"]: s for s in oud["segmenten"]}
    b = {s["naam"]: s for s in nieuw["segmenten"]}
    for naam in list(a) + [n for n in b if n not in a]:
        if naam not in b:
            uit.append(f"{naam}: vervallen")
        elif naam not in a:
            uit.append(f"{naam}: nieuw (Ø{b[naam]['diameter_mm']:g} × {b[naam]['lengte_mm']:g})")
        else:
            if a[naam]["diameter_mm"] != b[naam]["diameter_mm"]:
                uit.append(f"{naam}: Ø{a[naam]['diameter_mm']:g} → Ø{b[naam]['diameter_mm']:g}")
            if a[naam]["lengte_mm"] != b[naam]["lengte_mm"]:
                uit.append(f"{naam}: lengte {a[naam]['lengte_mm']:g} → {b[naam]['lengte_mm']:g}")
    sleutel = lambda p: sorted((k["segment"], k["breedte_mm"], k["diepte_mm"], k["lengte_mm"]) for k in p.get("spiebanen", []))
    if sleutel(oud) != sleutel(nieuw):
        uit.append("spiebanen gewijzigd")
    return uit


def nieuwe_revisie(p, reden, berekening=None):
    """Leg het ontwerp p vast als de volgende revisie in <ontwerpmap>/revisies/. Geeft de revisie (dict) terug."""
    bestaand = RV.lijst()
    letter = string.ascii_uppercase[len(bestaand)]
    pad = RV.map_() / f"{letter}.json"
    if pad.exists():
        raise FileExistsError(f"revisie {letter} bestaat al; een revisie wordt nooit overschreven")
    rev = {"revisie": letter, "datum": datetime.date.today().isoformat(), "reden": reden, "ontwerp": p,
           "berekening": berekening,
           "verschil": verschil(bestaand[-1]["ontwerp"], p) if bestaand else ["eerste vastlegging"]}
    pad.write_text(json.dumps(rev, ensure_ascii=False, indent=1), encoding="utf-8")
    return rev


# ------------------------------------------------------------------ de tools voor de agent
def lees_geheugen() -> dict:
    """Wat er al is: de revisies (letter, datum, reden), de laatste revisie (segmenten en d_min) en de
    wijzigingsverzoeken die nog niet verwerkt zijn. Begin hiermee."""
    revs = RV.lijst()
    verwerkt = set(AM.opdracht().get("verwerkte_wijzigingen", []))
    uit = {"revisies": [{"revisie": r["revisie"], "datum": r["datum"], "reden": r["reden"]} for r in revs],
           "open_wijzigingen": [w for w in RV.alle_wijzigingsverzoeken() if w not in verwerkt]}
    if revs:
        r = revs[-1]
        uit["laatste"] = {"revisie": r["revisie"], "segmenten": r["ontwerp"]["segmenten"],
                          "d_min_mm": (r.get("berekening") or {}).get("d_min_mm")}
    return uit


def lees_wijzigingsverzoek(wid: str) -> dict:
    """Lees een wijzigingsverzoek van de klant, bijv. 'WV-01': de tekst en de gewijzigde gegevens."""
    wv = RV.wijzigingsverzoek(wid)
    return wv if wv else {"fout": f"wijzigingsverzoek '{wid}' bestaat niet. Bestaand: {', '.join(RV.alle_wijzigingsverzoeken())}"}


def pas_opdracht_aan(wid: str) -> dict:
    """Verwerk een wijzigingsverzoek in de opdracht (opdracht_actueel.json in de ontwerpmap). Geeft de nieuwe
    opdracht terug, zoals lees_opdracht."""
    wv = RV.wijzigingsverzoek(wid)
    if not wv:
        return {"fout": f"wijzigingsverzoek '{wid}' bestaat niet"}
    opd = AM.opdracht()
    if wid in opd.get("verwerkte_wijzigingen", []):
        return {"fout": f"{wid} is al verwerkt"}
    (AM.ontwerpmap() / "opdracht_actueel.json").write_text(json.dumps(RV.pas_toe(opd, wv), ensure_ascii=False, indent=1),
                                                            encoding="utf-8")
    return OT.lees_opdracht()


def leg_revisie_vast(reden: str) -> dict:
    """Leg het huidige ontwerp (de laatste maak_as) vast als nieuwe revisie, met de reden (noem het wijzigingsverzoek).
    Geeft de revisieletter en de lijst met verschillen. Doe dit pas als controleer_eisen alle eisen goedkeurt."""
    if OT.STAAT["as"] is None:
        return {"fout": "er is nog geen nieuw ontwerp: roep eerst maak_as aan"}
    try:
        rev = nieuwe_revisie(OT.STAAT["as"], reden, OT.STAAT["berekening"])
    except FileExistsError as e:
        return {"fout": str(e)}
    return {"revisie": rev["revisie"], "verschil": rev["verschil"]}


TOOLS = {f.__name__: f for f in (lees_geheugen, lees_wijzigingsverzoek, pas_opdracht_aan, leg_revisie_vast)}
