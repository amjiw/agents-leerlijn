"""agent.py - stap O6: twee agenten en een poort. De ontwerpagent ontwerpt de as voor een gekozen belastinggeval; de
verificatie-agent rekent het ontwerp na met FEM en geeft een oordeel; code beslist of het door mag of naar de docent
gaat. Daarna vult deze code hoofdstuk 6 van het TCD.

  python agent.py                                   belastinggeval kettingwiel (uit de opdracht)
  python agent.py --belastinggeval riemschijf       of tandwiel
  python agent.py --uitwerking                      met de uitwerking van mijn_fem.py
  python agent.py --model claudecode                beide agenten met een echt model
"""
import html
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import agentbasis as AB  # noqa: E402
import asmodel as AM  # noqa: E402
import balk as BK  # noqa: E402
import model  # noqa: E402
import ontwerptools as OT  # noqa: E402
import rekenen as RK  # noqa: E402
import tcd as TCD  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import fem_tools as FT  # noqa: E402
else:
    import mijn_fem as FT  # noqa: E402

GEVAL = sys.argv[sys.argv.index("--belastinggeval") + 1] if "--belastinggeval" in sys.argv else None


def ontwerp_tools(geval):
    def lees_opdracht() -> dict:
        """De ontwerpopdracht, met het gekozen belastinggeval. Lees dit eerst."""
        return {**OT.lees_opdracht(), "belastinggeval": geval}
    return {**OT.TOOLS, "lees_opdracht": lees_opdracht}


def systeem_ontwerp(tools):
    return AB.systeem(
        "Je bent een ontwerpagent voor werktuigbouwkundige constructies. Ontwerp de aandrijfas volgens de opdracht, "
        "voor het belastinggeval uit de opdracht (geef het mee aan minimale_asdiameter). Werkwijze: opdracht lezen, "
        "minimale diameter, as bouwen, eisen controleren (aanpassen tot ze voldoen), doorsnede onder het wiel, tekening.",
        tools)


SYSTEEM_VERIFICATIE = AB.systeem(
    "Je bent de verificatie-agent. Je ontwerpt niets; je controleert het ontwerp van de ontwerpagent met een "
    "balkmodel (FEM) en de stijfheidseisen uit de kennisbank. Je bent kritisch: twijfel = niet akkoord.", FT.TOOLS,
    extra='\nJe Final Answer is alleen JSON: {"akkoord": true of false, "bevindingen": ["...", ...]}.')


def lees_oordeel(antwoord):
    m = re.search(r"\{.*\}", antwoord, re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except ValueError:
        d = {}
    return {"akkoord": d.get("akkoord") is True, "bevindingen": d.get("bevindingen", ["oordeel niet leesbaar"] if not d else [])}


def poort(oordeel, fem):
    """Code beslist, niet het model: alleen door als de verificatie-agent akkoord is EN de FEM-vergelijking en alle
    stijfheidseisen in de tooluitkomst kloppen. Anders gaat het ontwerp naar de docent."""
    code_ok = bool(fem) and fem["vergelijking"]["akkoord"] and all(s["ok"] for s in fem["stijfheid"])
    if oordeel["akkoord"] and code_ok:
        return "akkoord"
    if oordeel["akkoord"] and not code_ok:
        return "naar de docent (de verificatie-agent zei akkoord, maar de FEM-uitkomst niet)"
    return "naar de docent"


def orkestreer(model_naam=None, geval=None, toon=False):
    opd = AM.opdracht()
    geval = geval or opd.get("belastinggeval", "kettingwiel")
    for k in OT.STAAT:
        OT.STAAT[k] = None
    tools = ontwerp_tools(geval)
    a1, _, log1 = AB.draai(systeem_ontwerp(tools), f"Ontwerp de aandrijfas voor belastinggeval '{geval}'.", tools,
                           model_naam=model_naam, toon=toon)
    if OT.STAAT["as"] is None:
        return {"geval": geval, "status": "geen ontwerp", "ontwerp": a1}
    a2, _, log2 = AB.draai(SYSTEEM_VERIFICATIE, "Controleer het ontwerp van de ontwerpagent.", FT.TOOLS,
                           model_naam=model_naam, toon=toon)
    oordeel = lees_oordeel(a2)
    fem = AB.laatste(log2, "fem_controle", "vergelijking")
    return {"geval": geval, "ontwerp": a1, "oordeel": oordeel, "fem": fem, "status": poort(oordeel, fem),
            "berekening": OT.STAAT["berekening"], "as": OT.STAAT["as"]}


def sectie(u):
    r, f, p = u["berekening"], u["fem"], u["as"]
    gevallen = TCD.tabel(["Belastinggeval", "Askracht", "Gekozen"], [
        (k, html.escape(v["uitleg"]), "<b>ja</b>" if k == u["geval"] else "") for k, v in RK.BELASTINGGEVALLEN.items()])
    delen = [f"<p>Belastinggeval <b>{u['geval']}</b>: askracht F = {TCD.nl(r['F_N'], 0)} N, d<sub>min</sub> = {TCD.nl(r['d_min_mm'])} mm.</p>", gevallen]
    if f:
        delen.append(TCD.tabel(["Grootheid", "Handberekening", "FEM", "Verschil", "Akkoord"], [
            (v["grootheid"], TCD.nl(v["hand"]), TCD.nl(v["fem"]), f"{TCD.nl(v['verschil_pct'], 2)} %", "ja" if v["ok"] else "<b class='rood'>nee</b>")
            for v in f["vergelijking"]["verschillen"]]))
        delen.append(TCD.tabel(["Eis", "Waarde (FEM)", "Voldoet"], [
            (html.escape(s["eis"]), TCD.nl(s["waarde"], 5), "ja" if s["ok"] else "<b class='rood'>nee</b>") for s in f["stijfheid"]]))
        pos = AM.lagerposities(p)
        res = BK.fem(p, r["F_N"], pos["lagers_x_mm"][0], pos["lagers_x_mm"][1], pos["kettingwiel_x_mm"])
        delen.append(BK.svg_grafiek([("buigend moment (N·m)", res["x"], [m / 1000 for m in res["M_Nmm"]], "#1f5f8b")],
                                    "Momentenlijn (FEM)", "N·m"))
        delen.append(BK.svg_grafiek([("doorbuiging (µm)", res["x"], [v * 1000 for v in res["v_mm"]], "#b4561c")],
                                    "Doorbuiging (FEM)", "µm"))
    o = u["oordeel"]
    delen.append(f"<p><b>Verificatie-agent:</b> {'akkoord' if o['akkoord'] else 'niet akkoord'}. "
                 + html.escape(" ".join(o["bevindingen"])) + "</p>")
    kleur = "" if u["status"] == "akkoord" else " class='rood'"
    delen.append(f"<p><b>Poort:</b> <b{kleur}>{html.escape(u['status'])}</b>. De poort is code: alleen door als de "
                 "verificatie-agent akkoord is én de FEM-uitkomst alle eisen haalt.</p>")
    return "".join(delen)


def schrijf_tcd(u):
    if not u.get("fem"):
        print("Geen verificatie: het TCD is niet bijgewerkt.")
        return None
    TCD.schrijf_sectie("6", sectie(u), "O6", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    u = orkestreer(model.kies_model(), GEVAL, toon="--toon" in sys.argv)
    print("Belastinggeval:", u["geval"])
    print("Ontwerpagent:", u.get("ontwerp", "")[:200])
    if u.get("fem"):
        print("FEM:", u["fem"]["fem"], "| stijfheid:", [(s["id"], s["waarde"], s["ok"]) for s in u["fem"]["stijfheid"]])
        print("Verificatie-agent:", u["oordeel"])
    print("Poort:", u["status"], "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd(u)
    if pad:
        print("TCD bijgewerkt (hoofdstuk 6):", pad)
