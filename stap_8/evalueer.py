"""evalueer.py - stap 8: draai de agent over de evaluatieset en vergelijk opstellingen.

  python evalueer.py                         vier opstellingen met nepmodellen (gratis)
  python evalueer.py --model claudecode      jouw agent met harnas, met een echt model
  python evalueer.py --uitwerking            met evaluatie.py uit de uitwerking

Opstellingen: de agent met het volledige harnas, een kale agent zonder tools (nep-gokker), en een beoordelaar die
punten verzint (nep-verzinner), zonder en met verificateur. Uitkomst in rapport.json.
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import feedback as FB  # noqa: E402
import formaat  # noqa: E402
import kennisbank  # noqa: E402
import lus  # noqa: E402
import model  # noqa: E402
import tools as T  # noqa: E402
import verificatie  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import evaluatie as E  # noqa: E402
else:
    import mijn_evaluatie as E  # noqa: E402
T.kies_kennis(kennisbank)
EVALSET = HIER.parent / "materiaal" / "evalset"


def beoordeel(tcd_pad, model_naam, met_verificateur=True):
    T.kies_tcd(tcd_pad)
    antwoord, transcript, aanroepen = lus.draai(FB.systeem(), FB.VRAAG, T.TOOLS, model_naam)
    oordeel = FB.lees_oordeel(antwoord)
    if met_verificateur:
        oordeel, _ = verificatie.verifieer(oordeel, transcript)
    return oordeel, len(aanroepen)


def evalueer(model_naam, met_verificateur=True):
    verwacht = json.loads((EVALSET / "verwacht.json").read_text(encoding="utf-8"))
    resultaten = []
    for naam, juist in verwacht.items():
        oordeel, n_tools = beoordeel(EVALSET / f"{naam}.md", model_naam, met_verificateur)
        resultaten.append({"tcd": naam, "uitslag": E.vergelijk(FB.per_criterium(oordeel), juist), "tools": n_tools,
                           "formaatfouten": len(formaat.controleer(oordeel))})
    return E.samenvatting(resultaten), resultaten


OPSTELLINGEN = [("agent met harnas", "nep", True), ("kale agent (geen tools)", "nep-gokker", False),
                ("verzinner zonder verificateur", "nep-verzinner", False), ("verzinner met verificateur", "nep-verzinner", True)]

if __name__ == "__main__":
    opst = OPSTELLINGEN
    if "--model" in sys.argv:
        opst = [(f"agent met harnas ({model.kies_model()})", model.kies_model(), True)]
    rapport = {}
    print(f"{'opstelling':34} {'overeenst.':>10} {'gemist':>7} {'vals al.':>9} {'tools':>6}  concept?")
    for titel, m, verif in opst:
        s, res = evalueer(m, verif)
        rapport[titel] = {"model": m, "verificateur": verif, **s, "per_tcd": res}
        print(f"{titel:34} {s['overeenstemming']:>10.0%} {s['gemist']:>7} {s['vals_alarm']:>9} {s['gem_tools']:>6}  "
              f"{'ja' if E.mag_concept_schrijven(s) else 'nee'}")
    for titel, r in rapport.items():
        if r["faalwijzen"]:
            print(f"\n{titel}: " + ", ".join(f"{k} ({v}x)" for k, v in r["faalwijzen"].items()))
    (HIER / "rapport.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")
