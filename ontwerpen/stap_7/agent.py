"""agent.py - stap O7: de ontwerpagent tekent volgens de Skill 'as-tekening', en een hook (de tekencontrole) keurt
elke tekening na maak_tekening goed of af. Het harnasregister (harnas.json) zegt welke onderdelen er zijn; met een
ablatie meet je wat een onderdeel doet. Daarna vult deze code hoofdstuk 7 van het TCD.

  python agent.py                          met jouw controleer_tekening.py (skill/) en het nepmodel
  python agent.py --uitwerking             met de uitwerking
  python agent.py --model nep-slordig      een agent die eerst een verkeerde schaal kiest en het tekeningnummer vergeet
  python agent.py --ablatie                meet: alles aan, zonder hook (H6), zonder Skill (H7)  (nep-slordig)
  python agent.py --model claudecode
"""
import html
import importlib.util
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import agentbasis as AB  # noqa: E402
import asmodel as AM  # noqa: E402
import model  # noqa: E402
import ontwerptools as OT  # noqa: E402
import tcd as TCD  # noqa: E402
import tekening as TK  # noqa: E402

SKILL = HIER / ("uitwerking/skill/as-tekening" if "--uitwerking" in sys.argv else "skill/as-tekening")
spec = importlib.util.spec_from_file_location("controleer_tekening", SKILL / "scripts" / "controleer_tekening.py")
TC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TC)
HARNAS = json.loads((HIER / "harnas.json").read_text(encoding="utf-8"))


def maak_tekening(titel: str, tekeningnr: str, schaal: str = None) -> dict:
    """Maak de werktekening (SVG, A3) en het 3D-model van de huidige as. titel en tekeningnr uit de opdracht; schaal
    leeg laten = automatisch passend, of een van 2:1, 1:1, 1:2, 1:2,5, 1:5, 1:10. Elke maat wordt teruggemeten."""
    if OT.STAAT["as"] is None:
        return {"fout": "er is nog geen as: roep eerst maak_as aan"}
    if schaal is not None and schaal not in TK.SCHALEN:
        return {"fout": f"onbekende schaal '{schaal}'. Kies uit: {', '.join(TK.SCHALEN)}"}
    d_min = (OT.STAAT["berekening"] or {}).get("d_min_mm")
    uit = TCD.bewaar_ontwerp(OT.STAAT["as"], d_min, titel=titel, tekeningnr=tekeningnr, schaal=schaal)
    mislukt = [r for r in uit["maatcontrole"] if not r["ok"]]
    if mislukt:
        return {"fout": "maatcontrole: " + "; ".join(r["maat"] for r in mislukt)}
    return {"tekening": "tekening.svg", "schaal": schaal or "automatisch", "maten_gecontroleerd": len(uit["maatcontrole"])}


def tools():
    return {**{k: v for k, v in OT.TOOLS.items() if k not in ("maak_tekening", "doorsnede")}, "maak_tekening": maak_tekening}


def systeem(met_skill=True):
    skill = ""
    if met_skill:
        skill = "\n\nSkill 'as-tekening':\n" + (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
    return AB.systeem("Je bent een ontwerpagent voor werktuigbouwkundige constructies. Ontwerp de aandrijfas volgens de "
                      "opdracht en maak de werktekening." + skill, tools())


def hook(naam, uitkomst):
    """H6: na elke geslaagde maak_tekening draait de tekencontrole. Afgekeurd = een foutmelding als waarneming."""
    if naam != "maak_tekening" or not isinstance(uitkomst, dict) or "fout" in uitkomst:
        return uitkomst
    rapport = TC.controleer(AM.ontwerpmap())
    if all(r["ok"] for r in rapport):
        return {**uitkomst, "tekencontrole": "goedgekeurd (T1-T4)"}
    return {"fout": "tekening afgekeurd door de tekencontrole: " + TC.samenvatting(rapport) + ". Herstel en teken opnieuw."}


def agent(model_naam=None, uit=(), toon=False):
    """uit = harnasonderdelen die uitstaan, bijv. ("H6",) of ("H7",)."""
    for k in OT.STAAT:
        OT.STAAT[k] = None
    return AB.draai(systeem("H7" not in uit), "Ontwerp de aandrijfas van de rollenbaan en maak de werktekening.", tools(),
                    model_naam=model_naam, toon=toon, na_waarneming=None if "H6" in uit else hook)


def eindoordeel():
    if not (AM.ontwerpmap() / "tekening.svg").exists():
        return None
    return TC.controleer(AM.ontwerpmap())


def ablatie(model_naam="nep-slordig"):
    uitkomst = []
    for naam, uit in (("alles aan", ()), ("zonder hook (H6)", ("H6",)), ("zonder Skill (H7)", ("H7",))):
        for f in ("tekening.svg", "ontwerp.json"):
            (AM.ontwerpmap() / f).unlink(missing_ok=True)
        _, _, logboek = agent(model_naam, uit)
        r = eindoordeel() or []
        uitkomst.append({"variant": naam, "fouten": sum(len(x["fouten"]) for x in r), "regels_fout": [x["regel"] for x in r if not x["ok"]],
                         "maak_tekening": sum(1 for n, _, _ in logboek if n == "maak_tekening")})
    return uitkomst


def sectie(rapport, abl=None):
    delen = [TCD.tabel(["Regel", "Eis", "Resultaat"], [(r["regel"], html.escape(r["naam"]),
                       "goed" if r["ok"] else "<b class='rood'>" + html.escape("; ".join(r["fouten"])) + "</b>") for r in rapport])]
    delen.append("<h3>Harnasregister</h3>" + TCD.tabel(["Id", "Onderdeel", "Sinds", "Aanleiding"],
                 [(h["id"], html.escape(h["onderdeel"]), h["sinds"], html.escape(h["aanleiding"])) for h in HARNAS]))
    if abl:
        delen.append("<h3>Ablatie (agent die slordig tekent)</h3>" + TCD.tabel(["Variant", "Fouten in de eindtekening", "Regels fout", "Pogingen"],
                     [(a["variant"], a["fouten"], ", ".join(a["regels_fout"]) or "–", a["maak_tekening"]) for a in abl]))
    delen.append("<p class='klein'>De tekencontrole is de Skill-script <code>controleer_tekening.py</code>; dezelfde controle "
                 "werkt als hook in Claude Code (voorbeeld_claude_settings.json).</p>")
    return "".join(delen)


def schrijf_tcd(abl=None):
    r = eindoordeel()
    if not r:
        print("Geen tekening: het TCD is niet bijgewerkt.")
        return None
    TCD.schrijf_sectie("7", sectie(r, abl), "O7", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    m = model.kies_model()
    abl = None
    if "--ablatie" in sys.argv:
        abl = ablatie("nep-slordig" if m == "nep" else m)
        for a in abl:
            print(f"{a['variant']:22} fouten in de eindtekening: {a['fouten']}  ({', '.join(a['regels_fout']) or '-'}), pogingen: {a['maak_tekening']}")
    antwoord, _, logboek = agent(m)
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", [n for n, _, _ in logboek], "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd(abl)
    if pad:
        print("TCD bijgewerkt (hoofdstuk 7):", pad)
