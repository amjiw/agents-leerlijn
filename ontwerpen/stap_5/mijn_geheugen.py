"""mijn_geheugen.py - stap O5: het geheugen van de ontwerpagent. Vul TODO 1 en 2 in; draai daarna  python controleer.py

Het geheugen is de ontwerpmap zelf: revisies (A, B, ...) en de actuele opdracht. Een agent die morgen verdergaat,
leest die map; hij hoeft niets te onthouden. Een revisie wordt nooit overschreven.
"""
import datetime
import json
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kern"))
import asmodel as AM  # noqa: E402
import ontwerptools as OT  # noqa: E402
import revisies as RV  # noqa: E402


def verschil(oud, nieuw):
    """Leesbare lijst van verschillen tussen twee parametersets, per segmentnaam, bijvoorbeeld
    ["koppelingstap: Ø25 → Ø28", "tussenstuk: lengte 190 → 180", "spiebanen gewijzigd"]."""
    uit = []
    a = {s["naam"]: s for s in oud["segmenten"]}
    b = {s["naam"]: s for s in nieuw["segmenten"]}
    # TODO 1: loop over de namen. Ontbreekt een naam in b: "<naam>: vervallen"; nieuw in b: "<naam>: nieuw (...)".
    #         Anders: vergelijk diameter_mm ("<naam>: Ø25 → Ø28") en lengte_mm ("<naam>: lengte 190 → 180").
    #         Getallen netjes met :g. Voeg tot slot "spiebanen gewijzigd" toe als de spiebanen verschillen.
    return uit


def nieuwe_revisie(p, reden, berekening=None):
    """Leg het ontwerp p vast als de volgende revisie in <ontwerpmap>/revisies/. Geeft de revisie (dict) terug."""
    bestaand = RV.lijst()
    # TODO 2: de volgende letter is string.ascii_uppercase[len(bestaand)] (A, B, C, ...).
    #         Bestaat dat bestand al: raise FileExistsError (nooit overschrijven!).
    #         Maak rev = {"revisie", "datum" (vandaag, isoformat), "reden", "ontwerp": p, "berekening",
    #                     "verschil": verschil(<ontwerp van de vorige revisie>, p) of ["eerste vastlegging"]}
    #         en schrijf het als JSON naar RV.map_() / f"{letter}.json". Geef rev terug.
    raise NotImplementedError("TODO 2: nieuwe_revisie is nog niet gemaakt")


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
