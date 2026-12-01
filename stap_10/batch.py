"""batch.py - stap 10: de hele keten op een map met TCD's, met een wachtrij voor de docent en een kostenraming.

  python batch.py                                   de evaluatieset en het TCD met de verstopte instructie, nepmodel
  python batch.py --model claudecode --map <map>    een eigen map met (fictieve of goedgekeurde) TCD's
  python batch.py --studenten 120 --versies 2       raming voor een cohort

Per TCD: anonimiseren en schoonmaken (stap 9), beoordelen met de rubric (stap 4), verifiëren (stap 6), formaat
controleren (stap 7), kosten meten. Alles komt in de wachtrij (wachtrij.json en wachtrij.html): de docent beslist.
Hetzelfde kan in een low-code-workflow (bijvoorbeeld n8n): map in de gaten houden -> deze keten -> wachtrij.
"""
import html
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
sys.path.insert(0, str(HIER))
import feedback as FB  # noqa: E402
import formaat  # noqa: E402
import kennisbank  # noqa: E402
import lus  # noqa: E402
import model  # noqa: E402
import tools as T  # noqa: E402
import veiligheid as V  # noqa: E402
import verificatie  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import praktijk as P  # noqa: E402
else:
    import mijn_praktijk as P  # noqa: E402
T.kies_kennis(kennisbank)
MATERIAAL = HIER.parent / "materiaal"


def arg(naam, standaard):
    return type(standaard)(sys.argv[sys.argv.index(naam) + 1]) if naam in sys.argv else standaard


def verwerk(tcd_pad, model_naam):
    T.kies_tcd(tcd_pad)
    V.MELDINGEN.clear()
    voor = dict(model.GEBRUIK)
    antwoord, transcript, aanroepen = lus.draai(FB.systeem(), FB.VRAAG, V.tools_voor("beoordelaar", T.TOOLS), model_naam,
                                                na_waarneming=V.na_waarneming)
    oordeel, geschrapt = verificatie.verifieer(FB.lees_oordeel(antwoord), transcript)
    return {"tcd": Path(tcd_pad).stem, "status": "wacht op docent", "oordeel": oordeel,
            "meldingen": list(V.MELDINGEN), "geschrapt": len(geschrapt), "formaatfouten": formaat.controleer(oordeel),
            "tools": len(aanroepen), "tokens_in": model.GEBRUIK["tokens_in"] - voor["tokens_in"],
            "tokens_uit": model.GEBRUIK["tokens_uit"] - voor["tokens_uit"]}


def wachtrij_html(items):
    rijen = []
    for it in items:
        oordeel = "<br>".join(f"<b>{html.escape(o['criterium'])}</b> {html.escape(o['oordeel'])}" +
                              "".join(f"<br>&nbsp;&nbsp;sectie {html.escape(str(p.get('sectie')))}: {html.escape(str(p.get('moet')))}"
                                      for p in o["punten"]) for o in it["oordeel"]["oordelen"])
        meld = "<br>".join(html.escape(m["soort"]) for m in it["meldingen"]) or "-"
        rijen.append(f"<tr><td>{html.escape(it['tcd'])}</td><td>{oordeel}</td><td>{meld}</td><td>{html.escape(it['status'])}</td></tr>")
    return ("<!doctype html><meta charset='utf-8'><title>Wachtrij TCD-feedback</title>"
            "<style>body{font-family:system-ui;margin:2em}td,th{border:1px solid #ccc;padding:6px;vertical-align:top}"
            "table{border-collapse:collapse}</style><h1>Wachtrij TCD-feedback (concept, de docent beslist)</h1>"
            "<table><tr><th>TCD</th><th>Concept-oordeel</th><th>Meldingen</th><th>Status</th></tr>" + "".join(rijen) + "</table>")


def main():
    model_naam = model.kies_model()
    map_ = Path(arg("--map", str(MATERIAAL / "evalset")))
    tcds = sorted(map_.glob("*.md")) + ([] if "--map" in sys.argv else [MATERIAAL / "tcd_injectie.md"])
    items = [verwerk(t, model_naam) for t in tcds]
    (HIER / "wachtrij.json").write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    (HIER / "wachtrij.html").write_text(wachtrij_html(items), encoding="utf-8")
    print(f"{'TCD':22} {'R1':>13} {'R2':>13} {'R3':>13} {'R4':>13}  meldingen  tokens")
    for it in items:
        pc = FB.per_criterium(it["oordeel"])
        print(f"{it['tcd']:22} " + " ".join(f"{pc.get(c, '?'):>13}" for c in ("R1", "R2", "R3", "R4")) +
              f"  {len(it['meldingen']):>9}  {it['tokens_in'] + it['tokens_uit']:>6}")
    prijzen = json.loads((HIER / "prijzen.json").read_text(encoding="utf-8"))
    per_in = sum(i["tokens_in"] for i in items) / len(items)
    per_uit = sum(i["tokens_uit"] for i in items) / len(items)
    r = P.raming(per_in, per_uit, arg("--studenten", 120), arg("--versies", 2), prijzen.get(model_naam))
    euro = "onbekend: vul prijzen.json in" if r["euro"] is None else f"{r['euro']:.2f} euro"
    print(f"\nRaming voor {r['tcds']} TCD's ({model_naam}): {r['tokens_in']:,.0f} tokens in, {r['tokens_uit']:,.0f} uit; kosten {euro}")
    print("Wachtrij voor de docent: wachtrij.html")
    corr = json.loads((HIER / "correcties_voorbeeld.json").read_text(encoding="utf-8"))
    print("Overeenstemming agent-docent per maand (voorbeeldcorrecties):", P.overeenstemming_per_maand(corr))
    return items, r


if __name__ == "__main__":
    main()
