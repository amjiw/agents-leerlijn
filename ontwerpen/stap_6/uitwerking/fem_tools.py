"""fem_tools.py - UITWERKING van stap O6 (vergelijk met je eigen mijn_fem.py).

De ontwerpagent rekent met de handberekening (statisch bepaald: reacties en moment). De verificatie-agent rekent
dezelfde as door met een balkmodel (FEM) en vergelijkt. FEM geeft bovendien wat de handberekening niet geeft:
doorbuiging en hoekverdraaiing in de lagers. Een tweede agent heeft alleen zin als hij iets toevoegt; hier is dat zo.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kern"))
import asmodel as AM  # noqa: E402
import balk as BK  # noqa: E402
import kennis as K  # noqa: E402
import ontwerptools as OT  # noqa: E402
import rekenen as RK  # noqa: E402

GRENZEN = {"v_max_mm": 0.1, "theta_max_rad": 0.001, "bron": "ontwerpregels.md, § Doorbuiging en hoekverdraaiing"}


def element_stijfheid(EI, L):
    """4x4-stijfheidsmatrix van een Euler-Bernoulli-balkelement met lengte L en buigstijfheid EI.
    Vrijheidsgraden in deze volgorde: v1 (verplaatsing), theta1 (hoek), v2, theta2."""
    k = EI / L ** 3
    return [[12 * k, 6 * L * k, -12 * k, 6 * L * k],
            [6 * L * k, 4 * L * L * k, -6 * L * k, 2 * L * L * k],
            [-12 * k, -6 * L * k, 12 * k, -6 * L * k],
            [6 * L * k, 2 * L * L * k, -6 * L * k, 4 * L * L * k]]


def vergelijk(hand, fem, tolerantie=0.02):
    """Vergelijk handberekening en FEM. hand en fem zijn dicts met dezelfde sleutels (RA_N, RB_N, Mb_Nm).
    Geeft {"akkoord": bool, "verschillen": [{"grootheid", "hand", "fem", "verschil_pct", "ok"}, ...]}."""
    verschillen = []
    for k, h in hand.items():
        pct = round(100 * abs(fem[k] - h) / abs(h), 2) if h else (0.0 if fem[k] == 0 else 100.0)
        verschillen.append({"grootheid": k, "hand": h, "fem": fem[k], "verschil_pct": pct, "ok": pct <= 100 * tolerantie})
    return {"akkoord": bool(verschillen) and all(v["ok"] for v in verschillen), "verschillen": verschillen}


# ------------------------------------------------------------------ de tools van de verificatie-agent
def fem_controle() -> dict:
    """Reken de huidige as door met een balkmodel (FEM): reactiekrachten, buigend moment onder het wiel, doorbuiging en
    hoekverdraaiing in de lagers. Vergelijkt met de handberekening en toetst de stijfheidseisen."""
    p, r = OT.STAAT["as"], OT.STAAT["berekening"]
    if p is None or r is None:
        return {"fout": "er is nog geen ontwerp met berekening om te controleren"}
    pos = AM.lagerposities(p)
    xA, xB = pos["lagers_x_mm"]
    try:
        f = BK.fem(p, r["F_N"], xA, xB, pos["kettingwiel_x_mm"], stijfheid=element_stijfheid)
    except (ZeroDivisionError, ValueError, IndexError) as e:
        return {"fout": f"het balkmodel is niet op te lossen ({e}); controleer element_stijfheid"}
    hand = {"RA_N": r["RA_N"], "RB_N": r["RB_N"], "Mb_Nm": r["Mb_Nm"]}
    fem = {"RA_N": round(f["RA_N"], 1), "RB_N": round(f["RB_N"], 1), "Mb_Nm": round(f["Mb_onder_kracht_Nm"], 1)}
    v = abs(f["v_onder_kracht_mm"])
    th = max(abs(t) for t in f["theta_lagers_rad"])
    stijfheid = [{"id": "S1", "eis": f"doorbuiging onder het wiel ≤ {GRENZEN['v_max_mm']} mm", "waarde": round(v, 4),
                  "ok": v <= GRENZEN["v_max_mm"]},
                 {"id": "S2", "eis": f"hoekverdraaiing in de lagers ≤ {GRENZEN['theta_max_rad']} rad", "waarde": round(th, 5),
                  "ok": th <= GRENZEN["theta_max_rad"]}]
    return {"vergelijking": vergelijk(hand, fem), "fem": fem, "stijfheid": stijfheid, "bron_grenzen": GRENZEN["bron"],
            "knopen": f["knopen"], "belastinggeval": r.get("belastinggeval", "kettingwiel")}


def zoek_kennis(vraag: str) -> dict:
    """Zoek in de ontwerpregels, bijvoorbeeld naar 'doorbuiging hoekverdraaiing lager'."""
    return {"passages": K.zoek(vraag)}


TOOLS = {f.__name__: f for f in (zoek_kennis, fem_controle)}
