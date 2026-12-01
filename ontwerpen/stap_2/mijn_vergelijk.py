"""mijn_vergelijk.py - stap O2: welk model zet een omschrijving foutloos om in parameters? Vul de drie TODO's in en
draai daarna  python controleer.py

  python mijn_vergelijk.py                                   nep en nep-gokker (gratis)
  python mijn_vergelijk.py --modellen nep claudecode         met een echt model erbij
  python mijn_vergelijk.py --modellen anthropic:claude-opus-5-5 anthropic:claude-haiku-5-5 --runs 3

Gemeten per model: hoeveel antwoorden GELDIG zijn (bruikbare JSON die een as beschrijft), hoeveel GOED zijn (precies
de as uit de omschrijving), tokens en tijd. De referentie komt uit ontwerpvragen.json, niet uit een model.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
STAP = HIER.parent if HIER.name == "uitwerking" else HIER
spec = importlib.util.spec_from_file_location("agent_o2", STAP / "agent.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
M = A.model
import asmodel as AM  # noqa: E402  (agent.py zette kern/ al op het pad)


def lees_json(antwoord):
    """Haal de JSON uit het antwoord van het model. Modellen zetten er soms tekst of ```json omheen.
    Geeft een dict terug, of None als er geen geldige JSON in staat."""
    # TODO 1: zoek met re.search het stuk van de eerste '{' tot en met de laatste '}' (vlag re.S), en lees het met
    #         json.loads. Lukt dat niet (geen accolades, of een ValueError), geef dan None terug.
    return None


def fouten_in(p):
    """Lijst met fouten; leeg = bruikbaar voor het CAD-programma."""
    if p is None:
        return ["geen JSON gevonden"]
    # TODO 2: begin met de geometriecontrole AM.fouten(p) (die kent het CAD-gedeelte al). Voeg daarna zelf toe:
    #         elk segment moet een 'naam' hebben die een niet-lege tekst is ("segment 3: naam ontbreekt").
    #         Geef de lijst terug.
    return ["TODO 2: fouten_in is nog niet gemaakt"]


def goed(p, verwacht):
    """Precies de as uit de omschrijving? Zelfde segmenten (naam zonder hoofdlettergevoeligheid, lengte, diameter) in
    dezelfde volgorde, dezelfde spiebanen en dezelfde afschuining. Getallen mogen 0,01 mm verschillen."""
    if p is None:
        return False
    # TODO 3: vergelijk aantal en inhoud van de segmenten, daarna de spiebanen (segment, breedte_mm, diepte_mm,
    #         lengte_mm) en tot slot afschuining_mm. Tip: maak een hulpfunctie gelijk(a, b) = abs(a - b) <= 0.01.
    return False


def toets(model_naam, vragen, runs=1):
    for k in M.GEBRUIK:
        M.GEBRUIK[k] = 0
    rijen = []
    for v in vragen:
        for _ in range(runs):
            try:
                antwoord = A.parameterset(v["vraag"], model_naam)
            except Exception as e:  # noqa: BLE001  - een kapot antwoord telt als fout, de toets gaat door
                antwoord = f"FOUT: {e}"
            p = lees_json(antwoord)
            f = fouten_in(p)
            rijen.append({"id": v["id"], "geldig": not f, "goed": not f and goed(p, v["verwacht"]), "fouten": f})
    n = len(rijen)
    return {"model": model_naam, "geldig": sum(r["geldig"] for r in rijen) / n, "goed": sum(r["goed"] for r in rijen) / n,
            "tokens": M.GEBRUIK["tokens_in"] + M.GEBRUIK["tokens_uit"], "seconden": round(M.GEBRUIK["seconden"], 1),
            "fout": [r["id"] for r in rijen if not r["goed"]]}


if __name__ == "__main__":
    modellen = sys.argv[sys.argv.index("--modellen") + 1:] if "--modellen" in sys.argv else ["nep", "nep-gokker"]
    modellen = [m for m in modellen if not m.startswith("--")]
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 1
    if "--runs" in sys.argv:
        modellen = [m for m in modellen if m != str(runs)]
    vragen = json.loads((STAP / "ontwerpvragen.json").read_text(encoding="utf-8"))
    print(f"{'model':32} {'geldig':>7} {'goed':>6} {'tokens':>8} {'sec':>6}  fout bij")
    for m in modellen:
        r = toets(m, vragen, runs)
        print(f"{m:32} {r['geldig']:>7.0%} {r['goed']:>6.0%} {r['tokens']:>8} {r['seconden']:>6}  {', '.join(r['fout']) or '-'}")
