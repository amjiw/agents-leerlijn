"""agent.py - stap O5: de volgende dag. De ontwerpagent leest zijn geheugen (de ontwerpmap), verwerkt het
wijzigingsverzoek van de klant, past het ontwerp aan en legt het vast als nieuwe revisie. Daarna werkt deze code
hoofdstuk 1, 2, 3 en 5 van het TCD bij.

  python agent.py                      met jouw mijn_geheugen.py en het nepmodel
  python agent.py --uitwerking         met de uitwerking
  python agent.py --model claudecode   met een echt model
  python agent.py --opnieuw            wis eerst de revisies en de actuele opdracht (opnieuw oefenen)
"""
import html
import shutil
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import agentbasis as AB  # noqa: E402
import asmodel as AM  # noqa: E402
import eisen as EI  # noqa: E402
import model  # noqa: E402
import ontwerptools as OT  # noqa: E402
import rekenen as RK  # noqa: E402
import revisies as RV  # noqa: E402
import tcd as TCD  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import geheugen as G  # noqa: E402
else:
    import mijn_geheugen as G  # noqa: E402

TOOLS = {"lees_geheugen": G.lees_geheugen, "lees_wijzigingsverzoek": G.lees_wijzigingsverzoek,
         "pas_opdracht_aan": G.pas_opdracht_aan, "minimale_asdiameter": OT.minimale_asdiameter, "maak_as": OT.maak_as,
         "controleer_eisen": OT.controleer_eisen, "leg_revisie_vast": G.leg_revisie_vast}
SYSTEEM = AB.systeem(
    "Je bent een ontwerpagent voor werktuigbouwkundige constructies en je werkt verder aan een bestaand ontwerp. "
    "Lees eerst je geheugen. Verwerk open wijzigingsverzoeken: pas de opdracht aan, reken opnieuw, pas de as aan "
    "(houd wat niet hoeft te veranderen gelijk), controleer de eisen en leg het resultaat vast als nieuwe revisie "
    "met het wijzigingsverzoek als reden. Overschrijf nooit een eerdere revisie.", TOOLS)
VRAAG = "Goedemorgen. Werk verder aan de aandrijfas van de rollenbaan."


def begin_van_de_dag():
    """Het ontwerp van gisteren (stap O3) wordt revisie A, als er nog geen revisies zijn."""
    if RV.lijst():
        return None
    f = AM.ontwerpmap() / "ontwerp.json"
    opd = AM.opdracht(origineel=True)
    p = AM.standaard_as(opd)
    if f.exists():
        import json
        p = json.loads(f.read_text(encoding="utf-8"))
    return RV.nieuwe(p, "ontwerp uit stap O3 (eerste vastlegging)", RK.uit_opdracht(opd, AM.materialen()))


def opnieuw():
    shutil.rmtree(RV.map_(), ignore_errors=True)
    (AM.ontwerpmap() / "opdracht_actueel.json").unlink(missing_ok=True)


def agent(model_naam=None, toon=True):
    for k in OT.STAAT:
        OT.STAAT[k] = None
    begin_van_de_dag()
    return AB.draai(SYSTEEM, VRAAG, TOOLS, model_naam=model_naam, toon=toon)


def sectie_revisies():
    rijen = [(r["revisie"], r["datum"], html.escape(r["reden"]), html.escape("; ".join(r["verschil"])),
              TCD.nl((r.get("berekening") or {}).get("d_min_mm", 0)) + " mm") for r in RV.lijst()]
    return TCD.tabel(["Revisie", "Datum", "Reden", "Wijzigingen", "d_min"], rijen) + (
        "<p class='klein'>De revisies staan in de ontwerpmap (revisies/A.json, B.json, ...). Een revisie wordt nooit "
        "overschreven; de agent leest ze terug als geheugen.</p>")


def schrijf_tcd():
    revs = RV.lijst()
    if len(revs) < 2:
        print("Geen nieuwe revisie: het TCD is niet bijgewerkt.")
        return None
    r = revs[-1]
    p, ber = r["ontwerp"], r["berekening"]
    TCD.schrijf_sectie("1", TCD.sectie_opdracht(), f"O5 (revisie {r['revisie']})")
    TCD.schrijf_sectie("2", TCD.sectie_berekening(ber), f"O5 (revisie {r['revisie']})", ai=True)
    uit = TCD.bewaar_ontwerp(p, ber["d_min_mm"])
    TCD.schrijf_sectie("3", TCD.sectie_model(p, uit, EI.controleer(p, None, ber["d_min_mm"])), f"O5 (revisie {r['revisie']})", ai=True)
    TCD.schrijf_sectie("5", sectie_revisies(), "O5", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    if "--opnieuw" in sys.argv:
        opnieuw()
    antwoord, _, logboek = agent(model.kies_model())
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", [n for n, _, _ in logboek], "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd()
    if pad:
        print("TCD bijgewerkt (hoofdstuk 1, 2, 3 en 5):", pad)
