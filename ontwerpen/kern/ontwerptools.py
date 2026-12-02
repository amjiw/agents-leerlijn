"""ontwerptools.py - de gereedschapskist uit stap O3, als bouwsteen voor stap O4 en verder. Je hebt hem in O3 zelf
gebouwd; hier staat hij één keer, zodat elke volgende stap alleen zijn eigen tools toevoegt.

Nieuw ten opzichte van O3: minimale_asdiameter kent het belastinggeval (stap O6) en lees_opdracht leest de actuele
opdracht (na een wijzigingsverzoek, stap O5).

Elke tool geeft een dict terug. Bij een fout: {"fout": "..."} met een uitleg waarmee het MODEL zich kan herstellen.
De docstring is de handleiding voor het model: agent.py en mcp_server.py sturen hem mee. Schrijf hem dus voor een
lezer die alleen deze tekst ziet.

De tools onthouden het huidige ontwerp in STAAT: maak_as zet de as klaar, doorsnede en maak_tekening werken ermee.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asmodel as AM  # noqa: E402
import eisen as EI  # noqa: E402
import rekenen as RK  # noqa: E402
import tcd as TCD  # noqa: E402

STAAT = {"as": None, "berekening": None, "Re_MPa": None, "veiligheid": None}


def lees_opdracht() -> dict:
    """De ontwerpopdracht: belasting, materiaal (met vloeigrens), de onderdelen die op de as komen (met boring en
    zittinglengte) en de eisen E1..E6. Lees dit eerst."""
    opd = {k: v for k, v in AM.opdracht().items() if not k.startswith("_")}
    mat = AM.materialen()[opd["materiaal"]]
    opd["materiaal"] = {"naam": opd["materiaal"], "vloeigrens_MPa": mat["vloeigrens_MPa"], "dichtheid_kg_m3": mat["dichtheid_kg_m3"]}
    return opd


def minimale_asdiameter(P_kW: float, n_omw_min: float, kettingwiel_d_mm: float, a_mm: float, L_mm: float,
                        Re_MPa: float, veiligheid: float, belastinggeval: str = "kettingwiel") -> dict:
    """Statische sterkteberekening: koppel, askracht, lagerreacties, buigend en equivalent moment en de minimale
    asdiameter in mm. a_mm = afstand wiel tot lager A, L_mm = lagerafstand. belastinggeval: kettingwiel, riemschijf
    of tandwiel."""
    if belastinggeval not in RK.BELASTINGGEVALLEN:
        return {"fout": f"onbekend belastinggeval '{belastinggeval}'. Kies uit: {', '.join(RK.BELASTINGGEVALLEN)}"}
    if min(P_kW, n_omw_min, kettingwiel_d_mm, L_mm, Re_MPa, veiligheid) <= 0 or not 0 < a_mm < L_mm:
        return {"fout": "alle waarden moeten positief zijn en a_mm moet tussen 0 en L_mm liggen"}
    r = RK.asberekening(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, Re_MPa, veiligheid, belastinggeval)
    r["belastinggeval"] = belastinggeval
    STAAT.update(berekening=r, Re_MPa=Re_MPa, veiligheid=veiligheid)
    return r


def maak_as(segmenten: list, spiebanen: list = None, afschuining_mm: float = 1.0) -> dict:
    """Bouw de as. segmenten: [{"naam", "lengte_mm", "diameter_mm"}, ...] van links naar rechts; gebruik de namen
    uit de opdracht (lagerzitting A, kettingwielzitting, ...). spiebanen: [{"segment": index (0 = links),
    "breedte_mm", "diepte_mm", "lengte_mm"}]. Geeft massa, lengte en de posities van lagers en kettingwiel."""
    p = {"segmenten": segmenten, "spiebanen": spiebanen or [], "afschuining_mm": afschuining_mm}
    f = AM.fouten(p)
    if f:
        return {"fout": "de as is niet gebouwd: " + "; ".join(f)}
    STAAT["as"] = p
    pos = AM.lagerposities(p)
    m = AM.massa(p, lees_opdracht()["materiaal"]["dichtheid_kg_m3"])
    return {"gebouwd": True, "lengte_mm": m["lengte_mm"], "massa_kg": m["massa_kg"], **pos,
            "volgende": "controleer de eisen met controleer_eisen"}


def controleer_eisen() -> dict:
    """Toets de huidige as aan de eisen E1..E6 uit de opdracht (lagerafstand, positie kettingwiel, boringen,
    minimale diameter, schouder bij het kettingwiel, lagerschouders). Doe eerst minimale_asdiameter en maak_as."""
    if STAAT["as"] is None:
        return {"fout": "er is nog geen as: roep eerst maak_as aan"}
    d_min = STAAT["berekening"]["d_min_mm"] if STAAT["berekening"] else None
    e = EI.controleer(STAAT["as"], None, d_min)
    return {"eisen": e, "alle_ok": all(x["ok"] for x in e)}


def doorsnede(x_mm: float) -> dict:
    """Doorsnede van de huidige as op x_mm (vanaf het linker uiteinde): diameter, weerstandsmomenten (met spiebaan als
    die daar zit), de momenten op die plaats en de spanningen: buiging, wringing en von Mises, met de toelaatbare
    spanning (vloeigrens / veiligheid)."""
    if STAAT["as"] is None or STAAT["berekening"] is None:
        return {"fout": "roep eerst minimale_asdiameter en maak_as aan"}
    p, r = STAAT["as"], STAAT["berekening"]
    ds = AM.doorsnede(p, x_mm)
    if "fout" in ds:
        return ds
    pos = AM.lagerposities(p)
    if len(pos["lagers_x_mm"]) != 2 or pos["kettingwiel_x_mm"] is None:
        return {"fout": "de as heeft geen twee lagerzittingen en een kettingwielzitting (kijk naar de namen)"}
    xA, xB = pos["lagers_x_mm"]
    mom = RK.momenten_op(x_mm, xA, xB, pos["kettingwiel_x_mm"], r["F_N"], r["T_Nm"], AM.lengte(p))
    sigma_b = mom["Mb_Nm"] * 1000 / ds["W_b_mm3"]
    tau = mom["T_Nm"] * 1000 / ds["W_t_mm3"]
    sigma_v = math.sqrt(sigma_b ** 2 + 3 * tau ** 2)
    toelaatbaar = STAAT["Re_MPa"] / STAAT["veiligheid"]
    return {**ds, **mom, "sigma_b_MPa": round(sigma_b, 1), "tau_MPa": round(tau, 1), "sigma_v_MPa": round(sigma_v, 1),
            "toelaatbaar_MPa": round(toelaatbaar, 1), "voldoet": sigma_v <= toelaatbaar}


def maak_tekening() -> dict:
    """Maak de werktekening (SVG, A3) en het 3D-model (STL) van de huidige as in de ontwerpmap. Elke maat op de
    tekening wordt teruggemeten in het 3D-model; klopt er één niet, dan wordt de tekening afgekeurd."""
    if STAAT["as"] is None:
        return {"fout": "er is nog geen as: roep eerst maak_as aan"}
    d_min = STAAT["berekening"]["d_min_mm"] if STAAT["berekening"] else None
    uit = TCD.bewaar_ontwerp(STAAT["as"], d_min)
    mislukt = [r for r in uit["maatcontrole"] if not r["ok"]]
    if mislukt:
        return {"fout": "; ".join(f"maat {r['maat']} klopt niet: tekening {r['tekening']}, gemeten {r['gemeten']}" for r in mislukt)}
    return {"tekening": "tekening.svg", "model": "as.stl", "maten_gecontroleerd": len(uit["maatcontrole"]),
            "massa_kg": uit["massa"]["massa_kg"]}


TOOLS = {f.__name__: f for f in (lees_opdracht, minimale_asdiameter, maak_as, controleer_eisen, doorsnede, maak_tekening)}
