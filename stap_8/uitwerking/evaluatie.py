"""evaluatie.py - stap 8 (uitwerking): de agent naast het juiste oordeel leggen en tellen wat er misgaat.

De evaluatieset zijn acht fictieve TCD's met een bekend juist oordeel per criterium (materiaal/evalset/verwacht.json,
uitgerekend met de formules, los van de tools van de agent). Wat telt:
- overeenstemming: het deel van de oordelen (TCD x criterium) dat gelijk is aan het juiste oordeel;
- gemist: er zit een fout in, maar de agent zegt 'voldoet' (het ergste: de student hoort niets);
- vals alarm: alles klopt, maar de agent zegt 'voldoet niet' (vervelend, de docent ziet het).
"""
import collections


def vergelijk(agent, verwacht):
    """Per criterium: 'goed', 'gemist' of 'vals alarm'. agent en verwacht zijn {criterium: oordeel}."""
    uit = {}
    for c, juist in verwacht.items():
        gegeven = agent.get(c)
        if gegeven == juist:
            uit[c] = "goed"
        elif juist == "voldoet niet":
            uit[c] = "gemist"
        else:
            uit[c] = "vals alarm"
    return uit


def samenvatting(resultaten):
    """resultaten = [{"tcd", "uitslag": {criterium: goed|gemist|vals alarm}, "tools": n}] -> cijfers + faalwijzen."""
    alle = [(r["tcd"], c, u) for r in resultaten for c, u in r["uitslag"].items()]
    n = len(alle)
    faal = collections.Counter(f"{u} {c}" for _, c, u in alle if u != "goed")
    geslaagd = [r["tools"] for r in resultaten if all(u == "goed" for u in r["uitslag"].values())]
    return {"overeenstemming": round(sum(u == "goed" for *_, u in alle) / n, 3) if n else 0.0,
            "gemist": sum(u == "gemist" for *_, u in alle),
            "vals_alarm": sum(u == "vals alarm" for *_, u in alle),
            "faalwijzen": dict(faal.most_common()),
            "kortste_pad": min(geslaagd) if geslaagd else None,
            "gem_tools": round(sum(r["tools"] for r in resultaten) / len(resultaten), 1) if resultaten else 0}


def mag_concept_schrijven(s, drempel=0.95):
    """De drempel: genoeg overeenstemming en nul gemiste fouten."""
    return s["overeenstemming"] >= drempel and s["gemist"] == 0
