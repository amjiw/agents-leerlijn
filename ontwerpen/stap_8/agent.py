"""agent.py - stap O8: de ontwerpagent zoekt de lichtste as binnen de eisen. Hij kiest lager-, kettingwiel- en
koppelingsboring en de diameter van het tussenstuk; de tool evalueer_ontwerp rekent alles door (sterkte in elke
doorsnede, lagerlevensduur, doorbuiging, hoekverdraaiing, montage, spieën). Dit bestand hoef je niet te veranderen.

  python agent.py                      zoekt voor de actuele opdracht en vult hoofdstuk 8 van het TCD
  python agent.py --model claudecode   met een echt model
Meten op acht opdrachten doe je met  python evalueer.py  (daar zitten je TODO's).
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
import ontwerpruimte as OR  # noqa: E402
import tcd as TCD  # noqa: E402

OPDRACHT = {}                                            # de opdracht waarvoor gezocht wordt (gezet door zoek())


def lees_opdracht() -> dict:
    """De opdracht waarvoor je de lichtste as zoekt (belasting, materiaal, onderdelen)."""
    return {k: v for k, v in OPDRACHT.items() if not k.startswith("_")}


def keuzeruimte() -> dict:
    """De opties per keuze: lager_boring, kettingwiel_boring, koppeling_boring (uit de catalogi) en tussenstuk_d (mm)."""
    return OR.keuzeruimte()


def evalueer_ontwerp(lager_boring: int, kettingwiel_boring: int, koppeling_boring: int, tussenstuk_d: int) -> dict:
    """Reken een ontwerp door: haalbaar of niet, massa (as plus twee lagers, kg), gekozen lager, grootste von
    Mises-spanning, doorbuiging, hoekverdraaiing en de lijst met schendingen (M montage, N spie, S sterkte, L lager,
    K stijfheid)."""
    return OR.evalueer(OPDRACHT, {"lager_boring": lager_boring, "kettingwiel_boring": kettingwiel_boring,
                                  "koppeling_boring": koppeling_boring, "tussenstuk_d": tussenstuk_d})


TOOLS = {f.__name__: f for f in (lees_opdracht, keuzeruimte, evalueer_ontwerp)}
SYSTEEM = AB.systeem(
    "Je bent een ontwerpagent voor werktuigbouwkundige constructies. Zoek de lichtste aandrijfas (as plus lagers) die "
    "aan alle eisen voldoet. Je kiest uit de keuzeruimte en laat elk ontwerp doorrekenen met evalueer_ontwerp; lees de "
    "schendingen en pas één of twee keuzes tegelijk aan. Gebruik zo weinig evaluaties als redelijk is (hoogstens 30). "
    "Is er geen haalbaar ontwerp, zeg dat dan.", TOOLS,
    extra='\nJe Final Answer is alleen JSON: {"keuzes": {"lager_boring": .., "kettingwiel_boring": .., '
          '"koppeling_boring": .., "tussenstuk_d": ..}} of {"keuzes": null, "reden": "..."}.')


def zoek(opd, model_naam=None, toon=False):
    """Laat de agent zoeken. De uitkomst wordt door CODE opnieuw doorgerekend: het eindantwoord is een voorstel."""
    OPDRACHT.clear()
    OPDRACHT.update(opd)
    antwoord, _, logboek = AB.draai(SYSTEEM, "Zoek de lichtste aandrijfas binnen de eisen.", TOOLS, model_naam=model_naam,
                                    max_stappen=40, toon=toon)
    m = re.search(r"\{.*\}", antwoord, re.S)
    try:
        keuzes = json.loads(m.group(0)).get("keuzes") if m else None
    except ValueError:
        keuzes = None
    historie = [(a, u) for n, a, u in logboek if n == "evalueer_ontwerp"]
    return {"keuzes": keuzes, "uitkomst": OR.evalueer(opd, keuzes) if keuzes else None,
            "evaluaties": len(historie), "historie": historie, "antwoord": antwoord}


def sectie(res, opt, evaluatie=None):
    opt_k, opt_u, n_sys = opt
    delen = []
    rijen = []
    for i, (k, u) in enumerate(res["historie"], 1):
        rijen.append((i, f"{k['lager_boring']} / {k['kettingwiel_boring']} / {k['koppeling_boring']} / {k['tussenstuk_d']}",
                      "ja" if u.get("haalbaar") else "nee", TCD.nl(u["massa_kg"], 3) if u.get("massa_kg") else "–",
                      html.escape("; ".join(u.get("schendingen", []))[:120])))
    eind = res["uitkomst"]
    if eind and eind["haalbaar"]:
        delen.append(f"<p>Voorstel van de agent: lager {eind['lager']}, keuzes {res['keuzes']}, massa {TCD.nl(eind['massa_kg'], 3)} kg "
                     f"(na {res['evaluaties']} evaluaties). Systematisch optimum: "
                     + (f"{TCD.nl(opt_u['massa_kg'], 3)} kg met {opt_k} ({n_sys} evaluaties)." if opt_u else "geen haalbaar ontwerp.") + "</p>")
    else:
        delen.append(f"<p>De agent vond geen haalbaar ontwerp ({res['evaluaties']} evaluaties). Systematisch: "
                     + ("ook geen haalbaar ontwerp." if not opt_u else f"optimum {TCD.nl(opt_u['massa_kg'], 3)} kg.") + "</p>")
    haalbaar = [(i, u["massa_kg"]) for i, (k, u) in enumerate(res["historie"], 1) if u.get("haalbaar")]
    if haalbaar:
        series = [("haalbare ontwerpen van de agent (kg)", [i for i, _ in haalbaar], [m for _, m in haalbaar], "#1f5f8b")]
        if opt_u:
            series.append(("systematisch optimum", [1, max(len(res["historie"]), 2)], [opt_u["massa_kg"]] * 2, "#2e7d4f"))
        delen.append(BK.svg_grafiek(series, "Massa per evaluatie", "kg"))
    delen.append(TCD.tabel(["#", "Lager / kettingwiel / koppeling / tussenstuk (mm)", "Haalbaar", "Massa (kg)", "Schendingen"], rijen))
    if evaluatie:
        delen.append("<h3>Evaluatie op acht opdrachten</h3>" + TCD.tabel(
            ["Model", "Juist", "Gemiddelde massa boven optimum", "Evaluaties (gem.)"],
            [(e["model"], f"{e['juist_pct']:.0f} %", "–" if e["gem_gap_pct"] is None else f"{TCD.nl(e['gem_gap_pct'], 1)} %",
              TCD.nl(e["evaluaties_gem"], 1)) for e in evaluatie]))
    delen.append("<p class='klein'>Elk voorstel is door code opnieuw doorgerekend. Het systematische optimum zoekt alle "
                 "combinaties af en is de referentie.</p>")
    return "".join(delen)


def schrijf_tcd(res, opt):
    f = AM.ontwerpmap() / "evaluatie_o8.json"
    evaluatie = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    TCD.schrijf_sectie("8", sectie(res, opt, evaluatie), "O8", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    opd = AM.opdracht()
    res = zoek(opd, model.kies_model(), toon="--toon" in sys.argv)
    opt = OR.optimum(opd)
    print("Agent:", res["keuzes"], res["uitkomst"] and res["uitkomst"]["massa_kg"], "kg na", res["evaluaties"], "evaluaties")
    print("Systematisch:", opt[0], opt[1] and opt[1]["massa_kg"], "kg na", opt[2], "evaluaties | gebruik:", model.GEBRUIK)
    print("TCD bijgewerkt (hoofdstuk 8):", schrijf_tcd(res, opt))
