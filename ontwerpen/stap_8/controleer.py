"""controleer.py - werkt stap O8? Controleert mijn_evaluatie.py (of met --uitwerking de uitwerking), de zoekende agent
en hoofdstuk 8 van het TCD.

  python controleer.py
  python controleer.py --uitwerking
"""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o8_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import controle as C  # noqa: E402

C.kop("O8", "uitwerking/evaluatie.py" if C.UITW else "mijn_evaluatie.py")
EV = C.laad("ev", HIER / ("uitwerking/evaluatie.py" if C.UITW else "mijn_evaluatie.py"))
opt = {"massa_kg": 2.0, "haalbaar": True}
C.check(EV.score({"uitkomst": {"haalbaar": True, "massa_kg": 2.1}}, opt) == {"juist": True, "gap_pct": 5.0},
        "score: haalbaar voorstel 5 % zwaarder dan het optimum", "juist + gap_pct = 100 * (agent - optimum) / optimum (TODO 1)")
C.check(EV.score({"uitkomst": {"haalbaar": False, "massa_kg": 1.8}}, opt)["juist"] is False, "score: een onhaalbaar voorstel is fout",
        "kijk naar eigen['haalbaar']")
C.check(EV.score({"uitkomst": None}, None) == {"juist": True, "gap_pct": None}, "score: geen optimum en geen voorstel is juist",
        "als er geen haalbaar ontwerp bestaat, is 'niets voorstellen' het goede antwoord")
C.check(EV.score({"uitkomst": {"haalbaar": True, "massa_kg": 1.5}}, None)["juist"] is False, "score: een voorstel terwijl niets haalbaar is, is fout",
        "zonder optimum is elk voorstel fout")
s = EV.samenvatting("x", [{"juist": True, "gap_pct": 0.0, "evaluaties": 10}, {"juist": True, "gap_pct": 4.0, "evaluaties": 20},
                          {"juist": False, "gap_pct": None, "evaluaties": 30}])
C.check(abs(s["juist_pct"] - 66.67) < 0.1 and s["gem_gap_pct"] == 2.0 and s["evaluaties_gem"] == 20,
        f"samenvatting: {s}", "juist_pct, gemiddelde gap over de rijen met een gap, gemiddeld aantal evaluaties (TODO 2)")

A = C.laad("agent_o8", HIER / "agent.py")
import evalueer as E  # noqa: E402
E.EV = EV
klein = [v for v in E.EVALSET if v["id"] in ("01_basis", "03_zwaar", "08_riemschijf")]
sn, rijen = E.meet("nep", klein, toon=False)
C.check(sn["juist_pct"] == 100 and all(r["evaluaties"] < 60 for r in rijen),
        f"zoekende agent op 3 opdrachten: {sn['juist_pct']:.0f} % juist, evaluaties {[r['evaluaties'] for r in rijen]} (systematisch 780)",
        "de agent leest de schendingen en verbetert; bij de riemschijf hoort 'geen haalbaar ontwerp'")
sg, _ = E.meet("nep-gokker", klein, toon=False)
C.check(sg["juist_pct"] < sn["juist_pct"], f"een agent die gokt zonder te evalueren: {sg['juist_pct']:.0f} % juist",
        "de gokker kiest de kleinste opties; code rekent het voorstel na")
opd = A.AM.opdracht()
res = A.zoek(opd, "nep")
pad = A.schrijf_tcd(res, E.optimum(E.EVALSET[0]))
tekst = pad.read_text(encoding="utf-8") if pad else ""
C.check("8. Optimalisatie" in tekst and "Massa per evaluatie" in tekst, "het TCD heeft hoofdstuk 8 met de zoektocht en het optimum",
        "schrijf_tcd(res, optimum)")
C.einde("O8", "je meet hoe goed je agent optimaliseert: juist, afstand tot het optimum en het aantal evaluaties.")
