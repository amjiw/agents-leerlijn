"""controleer_omgeving.py - stap 0: staat alles klaar? Draai dit voordat je aan stap 1 begint.

  python controleer_omgeving.py                  controleert Python, de bestanden en het nepmodel
  python controleer_omgeving.py --model ...      test ook een echt model (zie hallo_model.py)
"""
import importlib.util
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
fouten = 0


def meld(ok, tekst, hulp=""):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok or not hulp else f"\n        -> {hulp}"))
    fouten += not ok


print("Stap 0: controle van je omgeving")
meld(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]} (3.10 of nieuwer nodig)",
     "installeer Python 3.12 via python.org en vink 'Add python.exe to PATH' aan")
for f in ["gedeeld/model.py", "gedeeld/nepmodel.py", "materiaal/tcd_ophangoog.md", "materiaal/materialen.json"]:
    meld((HIER.parent / f).exists(), f"bestand {f}", "pak de map leerlijn opnieuw uit; laat de mappenstructuur intact")

import model  # noqa: E402
try:
    a = model.vraag("Je bent een assistent.", "Hallo?", model="nep")
    meld("nepmodel" in a, "het nepmodel antwoordt")
except Exception as e:  # noqa: BLE001
    meld(False, f"het nepmodel antwoordt ({e})")

print("Optioneel (nodig vanaf stap 3, of voor een echt model):")
for pakket, waarvoor in [("mcp", "stap 3: MCP-server   (pip install mcp)"),
                         ("anthropic", "Claude via de API   (pip install anthropic)")]:
    print(("  OK    " if importlib.util.find_spec(pakket) else "  --    ") + waarvoor)

if "--model" in sys.argv:
    gekozen = model.kies_model()
    try:
        a = model.vraag("Antwoord met precies één woord.", "Zeg 'werkt'.", model=gekozen)
        meld(bool(a.strip()), f"model {gekozen} antwoordt: {a.strip()[:60]!r}")
    except BaseException as e:  # noqa: BLE001
        meld(False, f"model {gekozen} ({str(e)[:200]})",
             "controleer de sleutel (ANTHROPIC_API_KEY / LLM_API_KEY), of dat Claude Code ingelogd is, of dat Ollama draait")

print("\nStap 0 werkt: je kunt door naar stap 1." if not fouten else f"\n{fouten} probleem/problemen: los ze eerst op.")
sys.exit(1 if fouten else 0)
