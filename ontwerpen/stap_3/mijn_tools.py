"""mijn_tools.py - stap O3: de gereedschapskist van de ontwerpagent. Vul TODO 1 en 2 in; draai daarna  python controleer.py

Elke tool geeft een dict terug. Bij een fout: {"fout": "..."} met een uitleg waarmee het MODEL zich kan herstellen.
De docstring is de handleiding voor het model: agent.py en mcp_server.py sturen hem mee. Schrijf hem dus voor een
lezer die alleen deze tekst ziet.

De tools onthouden het huidige ontwerp in STAAT: maak_as zet de as klaar, doorsnede en maak_tekening werken ermee.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kern"))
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
                        Re_MPa: float, veiligheid: float) -> dict:
    """Statische sterkteberekening: koppel, kettingkracht, lagerreacties, buigend en equivalent moment en de minimale
    asdiameter in mm. a_mm = afstand kettingwiel tot lager A, L_mm = lagerafstand."""
    if min(P_kW, n_omw_min, kettingwiel_d_mm, L_mm, Re_MPa, veiligheid) <= 0 or not 0 < a_mm < L_mm:
        return {"fout": "alle waarden moeten positief zijn en a_mm moet tussen 0 en L_mm liggen"}
    r = RK.asberekening(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, Re_MPa, veiligheid)   # jouw tool uit stap O1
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
    # TODO 1: reken de spanningen uit (momenten in N·m, weerstandsmomenten in mm³, dus maal 1000 voor N·mm):
    #   sigma_b = Mb * 1000 / W_b         buigspanning (MPa)
    #   tau     = T  * 1000 / W_t         wringspanning (MPa)
    #   sigma_v = sqrt(sigma_b**2 + 3 * tau**2)        von Mises
    #   toelaatbaar = STAAT["Re_MPa"] / STAAT["veiligheid"]
    # Geef terug: alles uit ds en mom, plus sigma_b_MPa, tau_MPa, sigma_v_MPa, toelaatbaar_MPa (op 1 decimaal) en
    # "voldoet": sigma_v <= toelaatbaar.
    return {"fout": "TODO 1: doorsnede rekent de spanningen nog niet uit"}


def maak_tekening() -> dict:
    """Maak de werktekening (SVG, A3) en het 3D-model (STL) van de huidige as in de ontwerpmap. Elke maat op de
    tekening wordt teruggemeten in het 3D-model; klopt er één niet, dan wordt de tekening afgekeurd."""
    if STAAT["as"] is None:
        return {"fout": "er is nog geen as: roep eerst maak_as aan"}
    d_min = STAAT["berekening"]["d_min_mm"] if STAAT["berekening"] else None
    # TODO 2: laat TCD.bewaar_ontwerp(STAAT["as"], d_min) de bestanden schrijven. Die geeft een dict terug met o.a.
    #         "maatcontrole": een lijst regels {"maat", "tekening", "gemeten", "ok"}.
    #         Is er een regel met ok == False? Geef dan {"fout": "maat ... klopt niet: tekening ..., gemeten ..."}.
    #         Anders: {"tekening": "tekening.svg", "model": "as.stl", "maten_gecontroleerd": <aantal regels>,
    #                  "massa_kg": <uit uit["massa"]>}.
    return {"fout": "TODO 2: maak_tekening is nog niet gemaakt"}


TOOLS = {f.__name__: f for f in (lees_opdracht, minimale_asdiameter, maak_as, controleer_eisen, doorsnede, maak_tekening)}
