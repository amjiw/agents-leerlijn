"""agent.py - stap 5: feedback die meegroeit. De agent beoordeelt versie 0.1, bewaart dat, beoordeelt later
versie 1.0 en meldt welke feedback is opgevolgd. De vergelijking doet de code, niet het model.

  python agent.py                      met jouw mijn_geheugen.py en het nepmodel
  python agent.py --uitwerking         met het geheugen uit de uitwerking
  python agent.py --model claudecode   met een echt model
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import feedback as FB  # noqa: E402
import lus  # noqa: E402
import tools as T  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import geheugen  # noqa: E402
else:
    import mijn_geheugen as geheugen  # noqa: E402

import kennisbank  # noqa: E402
T.kies_kennis(kennisbank)
MATERIAAL = HIER.parent / "materiaal"


def beoordeel(tcd_pad, student, versie, model_naam=None):
    """Beoordeel één versie. De eerdere feedback gaat als context mee (voor een echt model), en het resultaat
    wordt bewaard. Geeft (oordeel, vergelijking met de vorige versie) terug."""
    T.kies_tcd(tcd_pad)
    g = geheugen.laad(student)
    vorige = list(g["versies"].values())[-1] if g["versies"] else None
    vraag = FB.VRAAG
    if vorige:
        vraag += ("\nEerdere feedback op dit TCD (ter informatie; beoordeel opnieuw op de huidige tekst):\n"
                  + FB.toon(vorige))
    antwoord, _, _ = lus.draai(FB.systeem(), vraag, T.TOOLS, model_naam)
    oordeel = FB.lees_oordeel(antwoord)
    geheugen.bewaar(student, versie, oordeel)
    return oordeel, (geheugen.vergelijk(vorige, oordeel) if vorige else [])


if __name__ == "__main__":
    model_naam = None
    student = "student_voorbeeld"
    geheugen.wis(student, bewaar_dagen=-1)                       # schone start voor de demonstratie
    o1, _ = beoordeel(MATERIAAL / "tcd_ophangoog.md", student, "0.1", model_naam)
    print("=== Versie 0.1 ===\n" + FB.toon(o1))
    o2, verschil = beoordeel(MATERIAAL / "tcd_ophangoog_v1.md", student, "1.0", model_naam)
    print("\n=== Versie 1.0 ===\n" + FB.toon(o2))
    print("\n=== Opgevolgd? ===")
    for v in verschil:
        print(f"  {v['criterium']} sectie {v['sectie']}: {v['status']}")
    print(f"\nGeheugen: {geheugen._pad(student)}")
