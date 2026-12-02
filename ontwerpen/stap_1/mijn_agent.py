"""mijn_agent.py - stap O1: je eerste ontwerpagent. Vul de vier TODO's in en draai daarna  python controleer.py

  python mijn_agent.py                     probeer je agent met het nepmodel (schrijft hoofdstuk 1 en 2 van het TCD)
  python mijn_agent.py --model claudecode  probeer je agent met een echt model

Kom je er niet uit? Kijk in uitwerking/agent.py, of laat je coding-agent één TODO tegelijk invullen en
leg daarna zelf uit wat de regel doet (werkwijze B, zie README).
"""
import json
import math
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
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
    # TODO 1: reken verder (eenheden! Re in MPa = N/mm², dus reken het moment in N·mm):
    #   RA = F * (L - a) / L   en   RB = F * a / L                 lagerreacties (N)
    #   Mb = RA * a / 1000                                         buigend moment onder het kettingwiel (N·m)
    #   Mv = sqrt(Mb**2 + 0.75 * T**2)                             equivalent moment, von Mises (N·m)
    #   d  = (32 * Mv * 1000 * veiligheid / (pi * Re)) ** (1/3)    minimale diameter (mm)
    # Geef alles terug in een dict, afgerond: T, Mb en Mv op 1 decimaal, F en de reacties op hele N, d op 1 decimaal.
    return {"fout": "TODO 1: minimale_asdiameter is nog niet af"}


TOOLS = {"minimale_asdiameter": minimale_asdiameter}


# ------------------------------------------------------------------ de lus
def agent(vraag, model_naam=None, max_stappen=6, toon=True):
    transcript = f"Vraag: {vraag}\n"
    aanroepen = []
    for stap in range(max_stappen):
        # TODO 2: laat het model stoppen vóór 'Observation:' (anders verzint het de waarneming zelf).
        #         Tip: model.vraag heeft een parameter stop=[...]
        uit = model.vraag(SYSTEEM, transcript, model=model_naam)
        transcript += uit.strip() + "\n"
        if toon:
            print(uit.strip())
        if "Final Answer:" in uit:
            return uit.split("Final Answer:", 1)[1].strip(), transcript, aanroepen
        # TODO 3: zoek de regel 'Action: {...}', lees de JSON (json.loads), zoek de tool op in TOOLS en voer hem
        #         uit met de args. Zet de uitkomst in 'waarneming' en voeg (actie, uitkomst) toe aan 'aanroepen'.
        #         Gaat er iets mis (geen Action, onbekende tool, foute JSON)? Zet dan een {"fout": ...} in
        #         'waarneming', zodat het model zich kan herstellen.
        waarneming = {"fout": "TODO 3: de actie wordt nog niet uitgevoerd"}
        # TODO 4: zet de waarneming als regel 'Observation: {...}' (json.dumps) achter het transcript.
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
