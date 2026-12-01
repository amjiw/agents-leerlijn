"""agent.py - stap 7: het harnas zichtbaar en meetbaar. De onderdelen staan in harnas.json; elk onderdeel kun je
uitzetten om te meten wat het doet (ablatie). Nieuw in deze stap: de hook die het uitvoerformaat controleert met het
script uit je Skill, en de agent één herkansing geeft.

  python agent.py                                beoordeling met het volledige harnas
  python agent.py --ablatie hook                 met en zonder hook (nepmodel nep-slordig)
  python agent.py --ablatie verificateur         met en zonder verificateur (nepmodel nep-verzinner)
  python agent.py --uitwerking ...               met de Skill uit de uitwerking
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle  # noqa: E402
import feedback as FB  # noqa: E402
import kennisbank  # noqa: E402
import lus  # noqa: E402
import tools as T  # noqa: E402
import verificatie  # noqa: E402

SKILL = HIER / ("uitwerking/skill" if "--uitwerking" in sys.argv else "skill") / "tcd-feedback"
CF = controle.laad("controleer_feedback", SKILL / "scripts" / "controleer_feedback.py")
T.kies_kennis(kennisbank)
HARNAS = json.loads((HIER / "harnas.json").read_text(encoding="utf-8"))


def beoordeel(tcd_pad=None, model_naam=None, uit=()):
    """Beoordeel met het harnas uit harnas.json, behalve de onderdelen in 'uit'."""
    aan = {h["onderdeel"]: h["aan"] and h["onderdeel"] not in uit for h in HARNAS}
    if tcd_pad:
        T.kies_tcd(tcd_pad)
    antwoord, transcript, _ = lus.draai(FB.systeem(), FB.VRAAG, T.TOOLS, model_naam)
    oordeel, pogingen = FB.lees_oordeel(antwoord), 1
    if aan["hook op het uitvoerformaat"]:
        fouten = CF.controleer(oordeel)
        if fouten:                                     # de hook houdt het tegen en geeft één herkansing
            vraag = FB.VRAAG + "\nFORMAATFOUT: je vorige antwoord is afgekeurd: " + "; ".join(fouten)
            antwoord, transcript, _ = lus.draai(FB.systeem(), vraag, T.TOOLS, model_naam)
            oordeel, pogingen = FB.lees_oordeel(antwoord), 2
    afgewezen = []
    if aan["verificateur"]:
        oordeel, afgewezen = verificatie.verifieer(oordeel, transcript)
    return oordeel, {"pogingen": pogingen, "formaatfouten": CF.controleer(oordeel), "geschrapt": len(afgewezen),
                     "verzonnen_over": sum("250" in str(p.get("moet")) for o in oordeel["oordelen"] for p in o["punten"])}


def ablatie(onderdeel):
    model_naam = {"hook op het uitvoerformaat": "nep-slordig", "verificateur": "nep-verzinner"}.get(onderdeel, "nep")
    met = beoordeel(model_naam=model_naam)[1]
    zonder = beoordeel(model_naam=model_naam, uit=(onderdeel,))[1]
    print(f"Ablatie '{onderdeel}' (model {model_naam})")
    print(f"  {'':22} {'met':>6} {'zonder':>8}")
    for k in ("formaatfouten", "verzonnen_over", "pogingen"):
        a, b = met[k], zonder[k]
        a, b = (len(a), len(b)) if isinstance(a, list) else (a, b)
        print(f"  {k:22} {a:>6} {b:>8}")
    return met, zonder


if __name__ == "__main__":
    if "--ablatie" in sys.argv:
        naam = sys.argv[sys.argv.index("--ablatie") + 1]
        ablatie({"hook": "hook op het uitvoerformaat"}.get(naam, naam))
    else:
        oordeel, info = beoordeel()
        print(FB.toon(oordeel))
        print("\nHarnas:", ", ".join(h["onderdeel"] for h in HARNAS if h["aan"]), "|", info)
