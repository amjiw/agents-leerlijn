"""agent.py - stap 4: de beoordelaar. Je agent haalt de rubric op uit de kennisbank, rekent alles na en geeft per
criterium een oordeel met bewijs, als JSON.

  python agent.py                      met jouw mijn_kennis.py en het nepmodel
  python agent.py --uitwerking         met de kennisbank uit de uitwerking
  python agent.py --model claudecode   met een echt model
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import feedback as FB  # noqa: E402
import lus  # noqa: E402
import model  # noqa: E402
import tools as T  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import kennis  # noqa: E402
else:
    import mijn_kennis as kennis  # noqa: E402
T.kies_kennis(kennis)


def beoordeel(tcd_pad=None, model_naam=None, toon=False):
    if tcd_pad:
        T.kies_tcd(tcd_pad)
    antwoord, transcript, aanroepen = lus.draai(FB.systeem(), FB.VRAAG, T.TOOLS, model_naam, toon=toon)
    return FB.lees_oordeel(antwoord), transcript, aanroepen


if __name__ == "__main__":
    oordeel, _, aanroepen = beoordeel(toon=True)
    print("\n=== Beoordeling (concept, de docent beslist) ===\n" + FB.toon(oordeel))
    print(f"\nToolaanroepen: {len(aanroepen)} | gebruik: {model.GEBRUIK}")
