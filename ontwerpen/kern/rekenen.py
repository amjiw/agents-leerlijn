"""rekenen.py - de sterkteberekening van de aandrijfas (de referentie; in stap 1 bouw je hem zelf als tool).

Model: as op twee lagers A en B (afstand L), het kettingwiel op afstand a van A trekt met kracht F loodrecht op de as.
Het koppel T loopt van het kettingwiel naar de koppelingstap. Statische toets met het equivalente moment
(von Mises): Mv = sqrt(Mb^2 + 0,75 * T^2) en d_min = (32 * Mv * S / (pi * Re))^(1/3).
Vermoeiing (kerven, wisselende buiging) komt later: deze toets is een eerste maat, geen eindcontrole.
"""
import math


BELASTINGGEVALLEN = {
    "kettingwiel": {"factor": 1.0, "uitleg": "F = 2·T/d"},
    "riemschijf": {"factor": 2.5, "uitleg": "F = 2,5 · 2·T/d (voorspanning van de riem)"},
    "tandwiel": {"factor": 1 / 0.9396926, "uitleg": "F = Ft / cos 20° met Ft = 2·T/d (rechte vertanding)"},
}


def belasting(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, geval="kettingwiel"):
    """Koppel, askracht, lagerreacties en het grootste buigend moment (onder het wiel). geval: zie BELASTINGGEVALLEN."""
    T_Nm = 9550 * P_kW / n_omw_min
    F_N = BELASTINGGEVALLEN[geval]["factor"] * 2 * T_Nm * 1000 / kettingwiel_d_mm
    RA_N = F_N * (L_mm - a_mm) / L_mm
    RB_N = F_N * a_mm / L_mm
    Mb_Nm = RA_N * a_mm / 1000
    return {"T_Nm": T_Nm, "F_N": F_N, "RA_N": RA_N, "RB_N": RB_N, "Mb_Nm": Mb_Nm}


def minimale_diameter(Mb_Nm, T_Nm, Re_MPa, veiligheid):
    Mv_Nm = math.sqrt(Mb_Nm ** 2 + 0.75 * T_Nm ** 2)
    d_mm = (32 * Mv_Nm * 1000 * veiligheid / (math.pi * Re_MPa)) ** (1 / 3)
    return {"Mv_Nm": Mv_Nm, "d_min_mm": d_mm}


def asberekening(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, Re_MPa, veiligheid, geval="kettingwiel"):
    """Alles in één keer, afgerond zoals een tool het teruggeeft."""
    b = belasting(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, geval)
    m = minimale_diameter(b["Mb_Nm"], b["T_Nm"], Re_MPa, veiligheid)
    return {"T_Nm": round(b["T_Nm"], 1), "F_N": round(b["F_N"]), "RA_N": round(b["RA_N"]), "RB_N": round(b["RB_N"]),
            "Mb_Nm": round(b["Mb_Nm"], 1), "Mv_Nm": round(m["Mv_Nm"], 1), "d_min_mm": round(m["d_min_mm"], 1)}


def momenten_op(x_mm, xA_mm, xB_mm, xkw_mm, F_N, T_Nm, x_eind_mm):
    """Buigend moment en wringend moment (N·m) op plaats x. Lagers op xA en xB, kettingwiel (kracht F) op xkw,
    het koppel loopt van het kettingwiel tot het einde van de as (de koppelingstap, rechts)."""
    L, a = xB_mm - xA_mm, xkw_mm - xA_mm
    RA = F_N * (L - a) / L
    if xA_mm <= x_mm <= xkw_mm:
        Mb = RA * (x_mm - xA_mm)
    elif xkw_mm < x_mm <= xB_mm:
        Mb = RA * (x_mm - xA_mm) - F_N * (x_mm - xkw_mm)
    else:
        Mb = 0.0
    T = T_Nm if xkw_mm <= x_mm <= x_eind_mm else 0.0
    return {"Mb_Nm": round(Mb / 1000, 1), "T_Nm": round(T, 1)}


def uit_opdracht(opdracht, materialen):
    mat = materialen[opdracht["materiaal"]]
    return asberekening(opdracht["vermogen_kW"], opdracht["toerental_omw_min"], opdracht["kettingwiel_d_mm"],
                        opdracht["kettingwiel_a_mm"], opdracht["lagerafstand_mm"], mat["vloeigrens_MPa"],
                        opdracht["veiligheid"], opdracht.get("belastinggeval", "kettingwiel"))
