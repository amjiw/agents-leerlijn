"""agent.py - stap 6: beoordelaar, verificateur en docentpoort. Drie rollen, één agent: de beoordelaar (het model)
schrijft een concept, de verificateur (code) schrapt wat niet te bewijzen is, en de docent beslist.

  python agent.py --model nep-verzinner          de beoordelaar verzint één punt: zie de verificateur ingrijpen
  python agent.py --uitwerking --model nep-verzinner
  python agent.py --model claudecode             met een echt model
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import feedback as FB  # noqa: E402
import kennisbank  # noqa: E402
import lus  # noqa: E402
import tools as T  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import verificatie  # noqa: E402
else:
    import mijn_verificatie as verificatie  # noqa: E402
T.kies_kennis(kennisbank)


def beoordeel_en_verifieer(tcd_pad=None, model_naam=None):
    if tcd_pad:
        T.kies_tcd(tcd_pad)
    antwoord, transcript, aanroepen = lus.draai(FB.systeem(), FB.VRAAG, T.TOOLS, model_naam)
    concept = FB.lees_oordeel(antwoord)
    schoon, afgewezen = verificatie.verifieer(concept, transcript)
    return concept, schoon, afgewezen, aanroepen


if __name__ == "__main__":
    concept, schoon, afgewezen, _ = beoordeel_en_verifieer()
    print("=== Concept van de beoordelaar ===\n" + FB.toon(concept))
    print(f"\n=== Verificateur: {len(afgewezen)} punt(en) geschrapt ===")
    for p in afgewezen:
        print(f"  {p['criterium']} sectie {p.get('sectie')}: {p['reden']}")
    print("\n=== Na verificatie (dit ziet de docent) ===\n" + FB.toon(schoon))
    besluit = verificatie.poort(schoon)
    print("\nBesluit van de docent:", besluit, "-> " + ("feedback gaat naar de student" if besluit == "goedgekeurd" else "er gaat niets naar de student"))
