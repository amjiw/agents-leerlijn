"""mijn_evaluatie.py - stap O8: hoe goed optimaliseert je agent? Vul TODO 1 en 2 in; draai daarna  python controleer.py

Per opdracht vergelijk je het voorstel van de agent met het systematische optimum (alle combinaties afgezocht).
"""


def score(agent_res, opt_uitkomst):
    """agent_res: uitkomst van agent.zoek() (met 'uitkomst' = door code herberekend, of None).
    opt_uitkomst: de uitkomst van het systematische optimum, of None als er geen haalbaar ontwerp is.
    Geeft {"juist": bool, "gap_pct": float of None}."""
    eigen = agent_res.get("uitkomst")
    # TODO 1: 'juist' betekent:
    #           - er is een optimum en het voorstel van de agent is haalbaar (eigen is niet None en eigen["haalbaar"]), of
    #           - er is geen optimum en de agent stelt ook niets voor (eigen is None).
    #         gap_pct = 100 * (massa agent - massa optimum) / massa optimum, op 1 decimaal; alleen als beide haalbaar
    #         zijn, anders None.
    return {"juist": False, "gap_pct": None}


def samenvatting(model_naam, rijen):
    """rijen: per opdracht {"juist", "gap_pct", "evaluaties"}.
    Geeft {"model", "juist_pct", "gem_gap_pct" (gemiddelde over de rijen met een gap, of None), "evaluaties_gem"}."""
    # TODO 2: juist_pct = 100 * aantal juist / aantal rijen; gem_gap_pct over de rijen waar gap_pct niet None is
    #         (op 1 decimaal); evaluaties_gem = gemiddeld aantal evaluaties.
    return {"model": model_naam, "juist_pct": 0.0, "gem_gap_pct": None, "evaluaties_gem": 0.0}
