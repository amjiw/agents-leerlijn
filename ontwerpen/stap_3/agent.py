"""agent.py - stap O3: de ontwerpagent. Hij leest de opdracht, rekent, bouwt de as, toetst de eisen, controleert de
spanning onder het kettingwiel en maakt de tekening. Daarna vult deze code hoofdstuk 1 t/m 3 van het TCD.

  python agent.py                          met jouw mijn_tools.py en het nepmodel
  python agent.py --uitwerking             met de tools uit de uitwerking
  python agent.py --model nep-slordig      een nepmodel dat eerst een fout ontwerp maakt en zich herstelt
  python agent.py --model claudecode       met een echt model

De lus is dezelfde die je in stap O1 bouwde (hier uit gedeeld/lus.py). Nieuw: de tools komen uit een eigen module,
de systeemprompt bouwt de toollijst uit de docstrings, en de tools onthouden het ontwerp.
"""
import inspect
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import lus  # noqa: E402
import model  # noqa: E402
import tcd as TCD  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import tools  # noqa: E402
else:
    import mijn_tools as tools  # noqa: E402

TOOLS = tools.TOOLS


def toollijst():
    regels = []
    for naam, f in TOOLS.items():
        uitleg = " ".join((inspect.getdoc(f) or "").split())
        regels.append(f"- {naam}{inspect.signature(f)}: {uitleg}".replace(" -> dict", ""))
    return "\n".join(regels)


SYSTEEM = f"""Je bent een ontwerpagent voor werktuigbouwkundige constructies. Je ontwerpt een aandrijfas volgens een
opdracht. Je rekent NOOIT zelf: elk getal komt uit een tool. Jij kiest de indeling en de maten; de tools bouwen,
rekenen, tekenen en controleren. Werkwijze: lees de opdracht, bepaal de minimale diameter, bouw de as, controleer de
eisen (pas de as aan tot alle eisen voldoen), controleer de spanning onder het kettingwiel en maak de tekening.

Tools:
{toollijst()}

Antwoord altijd in dit formaat, één stap per keer:
Thought: wat je nu gaat doen
Action: {{"tool": "<naam>", "args": {{...}}}}
Daarna stop je. Het systeem zet de uitkomst terug als
Observation: {{...}}
Als je klaar bent:
Thought: ...
Final Answer: een korte samenvatting van het ontwerp, met de getallen uit de tools."""

VRAAG = "Ontwerp de aandrijfas van de rollenbaan volgens de opdracht, met 3D-model en werktekening."


def agent(vraag=VRAAG, model_naam=None, toon=True):
    for k in tools.STAAT:
        tools.STAAT[k] = None
    return lus.draai(SYSTEEM, vraag, TOOLS, model_naam=model_naam, max_stappen=16, toon=toon)


def schrijf_tcd():
    """De hoofdstukken komen uit de STAAT van de tools (het gebouwde en gecontroleerde ontwerp), niet uit de tekst
    van het model."""
    S = tools.STAAT
    if S["as"] is None or S["berekening"] is None:
        print("Geen compleet ontwerp: het TCD is niet bijgewerkt.")
        return None
    import eisen as EI
    TCD.schrijf_sectie("1", TCD.sectie_opdracht(), "O3")
    TCD.schrijf_sectie("2", TCD.sectie_berekening(S["berekening"]), "O3", ai=True)
    uit = TCD.bewaar_ontwerp(S["as"], S["berekening"]["d_min_mm"])
    TCD.schrijf_sectie("3", TCD.sectie_model(S["as"], uit, EI.controleer(S["as"], None, S["berekening"]["d_min_mm"])), "O3", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    antwoord, _, aanroepen = agent(model_naam=model.kies_model())
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", [a["tool"] for a in aanroepen], "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd()
    if pad:
        print("TCD bijgewerkt (hoofdstuk 1 t/m 3):", pad)
