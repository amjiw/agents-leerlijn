"""evaluatie.py - UITWERKING van stap O8 (vergelijk met je eigen mijn_evaluatie.py)."""


def score(agent_res, opt_uitkomst):
    eigen = agent_res.get("uitkomst")
    if opt_uitkomst is None:
        return {"juist": eigen is None, "gap_pct": None}
    if eigen is None or not eigen["haalbaar"]:
        return {"juist": False, "gap_pct": None}
    return {"juist": True, "gap_pct": round(100 * (eigen["massa_kg"] - opt_uitkomst["massa_kg"]) / opt_uitkomst["massa_kg"], 1)}


def samenvatting(model_naam, rijen):
    gaps = [r["gap_pct"] for r in rijen if r["gap_pct"] is not None]
    return {"model": model_naam, "juist_pct": 100 * sum(r["juist"] for r in rijen) / len(rijen),
            "gem_gap_pct": round(sum(gaps) / len(gaps), 1) if gaps else None,
            "evaluaties_gem": sum(r["evaluaties"] for r in rijen) / len(rijen)}
