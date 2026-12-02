"""ontwerp_tcd.py - stap O10: van opdracht tot volledig TCD in één keer.

  python ontwerp_tcd.py                                   de actuele opdracht, nepmodel
  python ontwerp_tcd.py --opdracht varianten/opdracht_03.json --map uitvoer/student_03
  python ontwerp_tcd.py --model claudecode

De keten (elke stap uit de route, nu achter elkaar):
  1. de ontwerpagent zoekt de lichtste as binnen de eisen (O8; het model kiest, code rekent)
  2. sterkteberekening, lager- en spiekeuze met bron (O1, O4)
  3. FEM-verificatie met poort (O6)
  4. werktekening met maat- en tekencontrole (O3, O7)
  5. hoofdstuk 10: verantwoording (wat deed het model, wat deed code), tokens en kostenraming
Hoofdstuk 9 (vrijgave) blijft open: dat doet een mens (O9). Geen haalbaar ontwerp of een afgekeurde verificatie
= het TCD zegt dat, en het ontwerp gaat naar de docent.
"""
import html
import json
import os
import sys
import time
from pathlib import Path

HIER = Path(__file__).resolve().parent
ONTWERPEN = HIER.parent
if "--map" in sys.argv:
    os.environ["ONTWERPMAP"] = str(Path(sys.argv[sys.argv.index("--map") + 1]).resolve())
sys.path[:0] = [str(ONTWERPEN.parent / "gedeeld"), str(ONTWERPEN / "kern")]
import asmodel as AM  # noqa: E402
import balk as BK  # noqa: E402
import eisen as EI  # noqa: E402
import kennis as K  # noqa: E402
import model  # noqa: E402
import ontwerpruimte as OR  # noqa: E402
import rekenen as RK  # noqa: E402
import revisies as RV  # noqa: E402
import tcd as TCD  # noqa: E402
import tekencontrole as TC  # noqa: E402

import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("zoekagent_o8", ONTWERPEN / "stap_8" / "agent.py")
Z = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Z)


def prijzen():
    return json.loads((HIER / "prijzen.json").read_text(encoding="utf-8"))


def kosten(gebruik, model_naam):
    pr = prijzen().get("modellen", {}).get(model_naam.split(":")[-1] if ":" in model_naam else model_naam)
    if not pr or pr.get("invoer_per_mtok") is None or pr.get("uitvoer_per_mtok") is None:
        return None
    return gebruik["tokens_in"] / 1e6 * pr["invoer_per_mtok"] + gebruik["tokens_uit"] / 1e6 * pr["uitvoer_per_mtok"]


def keten(opd, model_naam="nep"):
    """Voert de hele keten uit en schrijft alle hoofdstukken (behalve 9). Geeft een samenvatting terug."""
    for k in model.GEBRUIK:
        model.GEBRUIK[k] = 0
    t0 = time.time()
    mat = AM.materialen()[opd["materiaal"]]
    r = RK.uit_opdracht(opd, AM.materialen())
    log = {"opdracht": opd["naam"], "stappen": []}
    TCD.schrijf_sectie("1", TCD.sectie_opdracht(opd), "O10")
    TCD.schrijf_sectie("2", TCD.sectie_berekening(r, opd), "O10", ai=True)

    # 1. optimaliseren (het enige deel waarin het model keuzes maakt)
    res = Z.zoek(opd, model_naam)
    opt = OR.optimum(opd)
    TCD.schrijf_sectie("8", Z.sectie(res, opt), "O10", ai=True)
    log["stappen"].append(("optimaliseren", "model", f"{res['evaluaties']} evaluaties"))
    if not res["uitkomst"] or not res["uitkomst"]["haalbaar"]:
        status = "geen haalbaar ontwerp gevonden: naar de docent"
        TCD.schrijf_sectie("10", sectie_verantwoording(log, status, model_naam, time.time() - t0), "O10")
        TCD.bouw()
        return {"status": status, "optimalisatie": res, "optimum": opt}
    p = OR.ontwerp(opd, res["keuzes"])
    opd = OR.opdracht_bij(opd, res["keuzes"])               # de gekozen onderdelen horen voortaan bij de opdracht
    (AM.ontwerpmap() / "opdracht_actueel.json").write_text(json.dumps(opd, ensure_ascii=False, indent=1), encoding="utf-8")
    TCD.schrijf_sectie("1", TCD.sectie_opdracht(opd), "O10 (onderdelen na optimalisatie)")
    (AM.ontwerpmap() / "ontwerp.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

    # 2. lager en spieën met bron (code; de keuzes van O4 zijn hier vastgelegd door de ontwerpruimte)
    lager = K.kies_lager(res["keuzes"]["lager_boring"], max(r["RA_N"], r["RB_N"]), opd["toerental_omw_min"], OR.L10H_EIS)
    bron_eis = K.zoek("levensduur lager rollenbaan uur")[0]["bron"]
    rijen = [("Lager", f"{lager['lager']} (C {TCD.nl(lager['C_kN'])} kN)", f"L10h = {TCD.nl(lager['L10h'], 0)} h ≥ {TCD.nl(OR.L10H_EIS, 0)} h",
              html.escape(lager["bron"] + " / eis: " + bron_eis))]
    for k in p["spiebanen"]:
        s = p["segmenten"][k["segment"]]
        sp = K.kies_spie(s["diameter_mm"])
        rijen.append((f"Spie {s['naam']} Ø{TCD.nl(s['diameter_mm'], 0)}", f"{sp['b_mm']} × {sp['h_mm']}, t1 = {TCD.nl(sp['t1_mm'])} mm, lengte {TCD.nl(k['lengte_mm'], 0)} mm",
                      "volgens de norm", html.escape(sp["bron"])))
    rijen.append(("Materiaal", opd["materiaal"], f"Re = {mat['vloeigrens_MPa']} MPa", "materialen.json"))
    TCD.schrijf_sectie("4", TCD.tabel(["Keuze", "Waarde", "Toetsing", "Bron"], rijen), "O10", ai=True)
    log["stappen"].append(("lager en spieën", "code", lager["lager"]))

    # 3. FEM-verificatie met poort
    pos = AM.lagerposities(p)
    xA, xB = pos["lagers_x_mm"]
    f = BK.fem(p, r["F_N"], xA, xB, pos["kettingwiel_x_mm"])
    verschil = max(abs(f["RA_N"] - r["RA_N"]) / r["RA_N"], abs(f["Mb_onder_kracht_Nm"] - r["Mb_Nm"]) / r["Mb_Nm"]) * 100
    v, th = abs(f["v_onder_kracht_mm"]), max(abs(t) for t in f["theta_lagers_rad"])
    poort_ok = verschil <= 2 and v <= 0.1 and th <= 0.001
    TCD.schrijf_sectie("6", TCD.tabel(["Controle", "Waarde", "Grens", "Akkoord"], [
        ("verschil hand / FEM (RA, Mb)", f"{TCD.nl(verschil, 2)} %", "≤ 2 %", "ja" if verschil <= 2 else "nee"),
        ("doorbuiging onder het wiel", f"{TCD.nl(v, 4)} mm", "≤ 0,1 mm", "ja" if v <= 0.1 else "nee"),
        ("hoekverdraaiing in de lagers", f"{TCD.nl(th, 5)} rad", "≤ 0,001 rad", "ja" if th <= 0.001 else "nee")])
        + BK.svg_grafiek([("buigend moment (N·m)", f["x"], [m / 1000 for m in f["M_Nmm"]], "#1f5f8b")], "Momentenlijn (FEM)", "N·m")
        + f"<p><b>Poort:</b> {'akkoord' if poort_ok else 'naar de docent'}.</p>", "O10", ai=True)
    log["stappen"].append(("FEM-verificatie", "code", "akkoord" if poort_ok else "naar de docent"))

    # 4. tekening met maat- en tekencontrole
    uit = TCD.bewaar_ontwerp(p, r["d_min_mm"], titel=opd["naam"], tekeningnr=opd["tekeningnr"])
    tc = TC.controleer(AM.ontwerpmap())
    TCD.schrijf_sectie("3", TCD.sectie_model(p, uit, EI.controleer(p, opd, r["d_min_mm"])), "O10", ai=True)
    TCD.schrijf_sectie("7", TCD.tabel(["Regel", "Eis", "Resultaat"], [(x["regel"], html.escape(x["naam"]),
                       "goed" if x["ok"] else "<b class='rood'>" + html.escape("; ".join(x["fouten"])) + "</b>") for x in tc]), "O10", ai=True)
    log["stappen"].append(("tekening", "code", "tekencontrole " + ("goed" if all(x["ok"] for x in tc) else "afgekeurd")))
    rev = RV.nieuwe(p, f"ontwerp uit de keten (O10) voor {opd['naam']}", r)
    TCD.schrijf_sectie("5", TCD.tabel(["Revisie", "Datum", "Reden", "Wijzigingen"], [
        (x["revisie"], x["datum"], html.escape(x["reden"]), html.escape("; ".join(x["verschil"]))) for x in RV.lijst()]), "O10")
    log["stappen"].append(("revisie vastleggen", "code", rev["revisie"]))
    status = "klaar voor vrijgave door een mens" if poort_ok and all(x["ok"] for x in tc) else "naar de docent"
    TCD.schrijf_sectie("10", sectie_verantwoording(log, status, model_naam, time.time() - t0), "O10")
    pad = TCD.bouw()
    return {"status": status, "tcd": str(pad), "keuzes": res["keuzes"], "massa_kg": res["uitkomst"]["massa_kg"],
            "optimum_kg": opt[1]["massa_kg"] if opt[1] else None, "gebruik": dict(model.GEBRUIK)}


def sectie_verantwoording(log, status, model_naam, seconden):
    g = model.GEBRUIK
    k = kosten(g, model_naam)
    rijen = [(s, wie, html.escape(w)) for s, wie, w in log["stappen"]]
    return (f"<p><b>Status:</b> {html.escape(status)}.</p>"
            + TCD.tabel(["Stap", "Gedaan door", "Uitkomst"], rijen)
            + TCD.tabel(["Model", "Aanroepen", "Tokens in", "Tokens uit", "Tijd", "Kosten"], [(
                html.escape(model_naam), g["aanroepen"], g["tokens_in"], g["tokens_uit"], f"{seconden:.1f} s",
                "vul prijzen.json in" if k is None else f"{k:.3f} (valuta uit prijzen.json)")])
            + "<p class='klein'>Het taalmodel deed alleen de keuzes in de optimalisatie. Berekeningen, catalogus- en "
              "normwaarden, FEM, tekening en alle controles zijn code. Hoofdstuk 9 (vrijgave) is voor een mens. "
              "Alle opdrachten in deze route zijn fictief.</p>")


if __name__ == "__main__":
    if "--opdracht" in sys.argv:
        opd = json.loads(Path(sys.argv[sys.argv.index("--opdracht") + 1]).read_text(encoding="utf-8"))
        AM.ontwerpmap().mkdir(parents=True, exist_ok=True)
        (AM.ontwerpmap() / "opdracht_actueel.json").write_text(json.dumps(opd, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        opd = AM.opdracht()
    m = model.kies_model()
    u = keten(opd, m)
    print(json.dumps({k: v for k, v in u.items() if k not in ("optimalisatie", "optimum")}, ensure_ascii=False, indent=1))
