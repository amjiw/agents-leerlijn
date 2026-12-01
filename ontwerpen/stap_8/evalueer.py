"""evalueer.py - stap O8: meet de zoekende agent op acht opdrachten (evalset.json) tegen het systematische optimum.

  python evalueer.py                                  nep en nep-gokker
  python evalueer.py --modellen nep claudecode        met een echt model (8 zoektochten; duurt even)
  python evalueer.py --uitwerking                     met de uitwerking van mijn_evaluatie.py
Schrijft de samenvatting ook naar de ontwerpmap (evaluatie_o8.json), voor hoofdstuk 8 van het TCD.
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import agent as A  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import evaluatie as EV  # noqa: E402
else:
    import mijn_evaluatie as EV  # noqa: E402

EVALSET = json.loads((HIER / "evalset.json").read_text(encoding="utf-8"))
_OPTIMA = {}


def optimum(v):
    if v["id"] not in _OPTIMA:
        _OPTIMA[v["id"]] = A.OR.optimum({**A.AM.opdracht(origineel=True), **v["wijzig"]})
    return _OPTIMA[v["id"]]


def meet(model_naam, evalset=EVALSET, toon=True):
    rijen = []
    for v in evalset:
        opd = {**A.AM.opdracht(origineel=True), **v["wijzig"]}
        res = A.zoek(opd, model_naam)
        k, u, n = optimum(v)
        s = EV.score(res, u)
        rijen.append({"id": v["id"], **s, "evaluaties": res["evaluaties"],
                      "agent_kg": res["uitkomst"]["massa_kg"] if res["uitkomst"] else None, "optimum_kg": u["massa_kg"] if u else None})
        if toon:
            print(f"  {v['id']:15} juist {str(s['juist']):5}  agent {rijen[-1]['agent_kg']}  optimum {rijen[-1]['optimum_kg']}  "
                  f"gap {s['gap_pct']}  evaluaties {res['evaluaties']}")
    return EV.samenvatting(model_naam, rijen), rijen


if __name__ == "__main__":
    modellen = sys.argv[sys.argv.index("--modellen") + 1:] if "--modellen" in sys.argv else ["nep", "nep-gokker"]
    modellen = [m for m in modellen if not m.startswith("--")]
    uit = []
    for m in modellen:
        print(m)
        s, _ = meet(m)
        uit.append(s)
    print(f"\n{'model':24} {'juist':>6} {'gap':>8} {'evaluaties':>11}   (systematisch: {optimum(EVALSET[0])[2]} evaluaties per opdracht)")
    for s in uit:
        gap = "-" if s["gem_gap_pct"] is None else f"{s['gem_gap_pct']} %"
        print(f"{s['model']:24} {s['juist_pct']:>5.0f}% {gap:>8} {s['evaluaties_gem']:>11.1f}")
    (A.AM.ontwerpmap()).mkdir(parents=True, exist_ok=True)
    (A.AM.ontwerpmap() / "evaluatie_o8.json").write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
