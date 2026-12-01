"""agent.py - UITWERKING van stap O1 (vergelijk met je eigen mijn_agent.py).

  python uitwerking/agent.py               probeer je agent met het nepmodel (schrijft hoofdstuk 1 en 2 van het TCD)
  python uitwerking/agent.py --model claudecode  probeer je agent met een echt model
"""
import json
import math
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[2] / "gedeeld"), str(HIER.parents[1] / "kern")]
import model  # noqa: E402

SYSTEEM = """Je bent een ontwerpassistent voor werktuigbouwkundige constructies.
Je rekent NOOIT zelf: elk getal haal je met een tool.

Tools:
- minimale_asdiameter(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, Re_MPa, veiligheid): minimale diameter in mm
  van een as op twee lagers (afstand L_mm) met een kettingwiel (diameter kettingwiel_d_mm) op a_mm van lager A, die
  vermogen P_kW overbrengt bij n_omw_min. Re_MPa = vloeigrens, veiligheid = veiligheidsfactor.

Antwoord altijd in dit formaat, één stap per keer:
Thought: wat je nu gaat doen
Action: {"tool": "<naam>", "args": {...}}
Daarna stop je. Het systeem zet de uitkomst terug als
Observation: {...}
Als je genoeg weet, schrijf je:
Thought: ...
Final Answer: je antwoord, met de getallen uit de tool."""


# ------------------------------------------------------------------ de tool: hier rekent de CODE
def minimale_asdiameter(P_kW, n_omw_min, kettingwiel_d_mm, a_mm, L_mm, Re_MPa, veiligheid):
    """Statische toets van de aandrijfas. Geeft {"T_Nm", "F_N", "RA_N", "RB_N", "Mb_Nm", "Mv_Nm", "d_min_mm"}
    of bij onzinnige invoer {"fout": "<uitleg voor het model>"}."""
    if min(P_kW, n_omw_min, kettingwiel_d_mm, L_mm, Re_MPa, veiligheid) <= 0 or not 0 < a_mm < L_mm:
        return {"fout": "alle waarden moeten positief zijn en a_mm moet tussen 0 en L_mm liggen"}
    T_Nm = 9550 * P_kW / n_omw_min                       # koppel uit vermogen en toerental
    F_N = 2 * T_Nm * 1000 / kettingwiel_d_mm             # kettingkracht: koppel / straal (T in N·mm!)
    RA_N = F_N * (L_mm - a_mm) / L_mm                    # lagerreacties
    RB_N = F_N * a_mm / L_mm
    Mb_Nm = RA_N * a_mm / 1000                           # buigend moment onder het kettingwiel
    Mv_Nm = math.sqrt(Mb_Nm ** 2 + 0.75 * T_Nm ** 2)     # equivalent moment (von Mises)
    d_mm = (32 * Mv_Nm * 1000 * veiligheid / (math.pi * Re_MPa)) ** (1 / 3)   # N·m -> N·mm: maal 1000
    return {"T_Nm": round(T_Nm, 1), "F_N": round(F_N), "RA_N": round(RA_N), "RB_N": round(RB_N),
            "Mb_Nm": round(Mb_Nm, 1), "Mv_Nm": round(Mv_Nm, 1), "d_min_mm": round(d_mm, 1)}


TOOLS = {"minimale_asdiameter": minimale_asdiameter}


# ------------------------------------------------------------------ de lus
def agent(vraag, model_naam=None, max_stappen=6, toon=True):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for stap in range(max_stappen):
        uit = model.vraag(SYSTEEM, transcript, stop=["Observation:"], model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip())
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        m = re.search(r"Action:\s*(\{.*\})", uit, re.S)
        if not m:
            waarneming = {"fout": "geen Action of Final Answer gevonden; volg het formaat"}
        else:
            try:
                actie = json.loads(m.group(1))
                naam = actie.get("tool")
                if naam not in TOOLS:
                    waarneming = {"fout": f"onbekende tool '{naam}'. Kies uit: {', '.join(TOOLS)}"}
                else:
                    waarneming = TOOLS[naam](**actie.get("args", {}))
                    aanroepen.append((actie, waarneming))
            except (ValueError, TypeError) as e:
                waarneming = {"fout": f"ongeldige actie: {e}"}
        transcript += "Observation: " + json.dumps(waarneming, ensure_ascii=False) + "\n"
        if toon:
            print("Observation:", waarneming)
    return "geen antwoord binnen het maximum aantal stappen", transcript, aanroepen


def vraag_uit_opdracht():
    import asmodel as AM
    o, mat = AM.opdracht(), AM.materialen()
    g = lambda x: f"{x:g}".replace(".", ",")
    return (f"Bepaal de minimale asdiameter van de aandrijfas. P = {g(o['vermogen_kW'])} kW, n = {g(o['toerental_omw_min'])} omw/min, "
            f"kettingwiel d = {g(o['kettingwiel_d_mm'])} mm, a = {g(o['kettingwiel_a_mm'])} mm, L = {g(o['lagerafstand_mm'])} mm, "
            f"Re = {g(mat[o['materiaal']]['vloeigrens_MPa'])} MPa, veiligheid S = {g(o['veiligheid'])}.")


def schrijf_tcd(aanroepen):
    """Het TCD krijgt de getallen uit de TOOL (de laatste geslaagde aanroep), niet uit de tekst van het model."""
    import tcd as TCD
    geslaagd = [u for _, u in aanroepen if isinstance(u, dict) and "d_min_mm" in u]
    if not geslaagd:
        print("Geen geslaagde berekening: het TCD is niet bijgewerkt.")
        return None
    TCD.schrijf_sectie("1", TCD.sectie_opdracht(), "O1")
    TCD.schrijf_sectie("2", TCD.sectie_berekening(geslaagd[-1]), "O1", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    antwoord, _, aanroepen = agent(vraag_uit_opdracht())
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", len(aanroepen), "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd(aanroepen)
    if pad:
        print("TCD bijgewerkt (hoofdstuk 1 en 2):", pad)
