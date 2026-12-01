"""mijn_vergelijk.py - stap 2: vul de TODO's in en draai daarna  python controleer.py

 welk model past bij je agent? Dezelfde agent, dezelfde tien vragen,
verschillende modellen. Gemeten: score, gebruikte tools, tokens en tijd.

  python vergelijk.py                                         nep en nep-gokker (gratis)
  python vergelijk.py --modellen nep claudecode               met een echt model erbij
  python vergelijk.py --modellen anthropic:claude-opus-5-5 anthropic:claude-haiku-5-5 --runs 3

De referentie komt NIET uit de agent: deze code rekent elke vraag zelf na met de formule (onafhankelijk van
de tool in agent.py). Een correct getal dat niet uit het antwoord te lezen is, telt als fout.
"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
STAP = HIER.parent if HIER.name == "uitwerking" else HIER
spec = importlib.util.spec_from_file_location("agent", STAP / "agent.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
M = A.model
TOLERANTIE = 0.01                                          # 1 % afwijking mag (afronding)


def referentie(v):
    return v["F_N"] / (math.pi * v["d_mm"] ** 2 / 4)


def getal_uit(antwoord):
    """Het laatste getal vóór 'MPa' in het antwoord, met komma of punt als decimaalteken; None als er geen is."""
    # TODO 1: zoek met re.findall alle getallen die vlak voor 'MPa' staan (komma of punt), neem het laatste en
    #         zet het om naar float (komma -> punt). Geen getal gevonden? Geef None terug.
    return None


def goed(gevonden, ref):
    # TODO 2: goed als er een getal is en het hoogstens TOLERANTIE (1 %) van de referentie afwijkt.
    return False


def toets(model_naam, vragen, runs=1):
    for k in M.GEBRUIK:
        M.GEBRUIK[k] = 0
    rijen = []
    for v in vragen:
        for _ in range(runs):
            try:
                antwoord, _, aanroepen = A.agent(v["vraag"], model_naam=model_naam, toon=False)
            except Exception as e:  # noqa: BLE001  - een kapot antwoord telt als fout, de toets gaat door
                antwoord, aanroepen = f"FOUT: {e}", []
            g = getal_uit(antwoord)
            rijen.append({"id": v["id"], "goed": goed(g, referentie(v)), "gevonden": g,
                          "referentie": round(referentie(v), 1), "tools": len(aanroepen)})
    n = len(rijen)
    return {"model": model_naam, "score": sum(r["goed"] for r in rijen) / n,
            "met_tool": sum(r["tools"] > 0 for r in rijen) / n,
            "tokens_per_vraag": round((M.GEBRUIK["tokens_in"] + M.GEBRUIK["tokens_uit"]) / n),
            "sec_per_vraag": round(M.GEBRUIK["seconden"] / n, 2), "rijen": rijen}


def main():
    # TODO 3 (na de controle): zet hier ook een echt model bij, bijvoorbeeld "claudecode" of een lokaal model.
    modellen = sys.argv[sys.argv.index("--modellen") + 1:] if "--modellen" in sys.argv else ["nep", "nep-gokker"]
    modellen = [m for m in modellen if not m.startswith("--")]
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 1
    if "--runs" in modellen:
        modellen = modellen[:modellen.index("--runs")]
    vragen = json.loads((STAP / "minitoets.json").read_text(encoding="utf-8"))
    uitslag = [toets(m, vragen, runs) for m in modellen]
    print(f"\n{'model':38} {'score':>6} {'met tool':>9} {'tokens/vraag':>13} {'s/vraag':>8}")
    for u in uitslag:
        print(f"{u['model']:38} {u['score']:6.0%} {u['met_tool']:9.0%} {u['tokens_per_vraag']:13} {u['sec_per_vraag']:8}")
    for u in uitslag:
        fout = [r for r in u["rijen"] if not r["goed"]]
        if fout:
            print(f"\n{u['model']}: fout bij " + ", ".join(f"vraag {r['id']} ({r['gevonden']} i.p.v. {r['referentie']})" for r in fout[:5]))
    (STAP / "resultaten.json").write_text(json.dumps(uitslag, indent=1), encoding="utf-8")
    return uitslag


if __name__ == "__main__":
    main()
