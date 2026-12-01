"""maak_varianten.py - stap O10: unieke opdrachten per student, met nakijkmodel.

  python maak_varianten.py --aantal 30 --seed 2027
  python maak_varianten.py --aantal 30 --seed 2027 --uitwerking      met de uitwerking van mijn_praktijk.py

Schrijft naar varianten/: opdracht_01.json ... (voor de studenten) en nakijkmodel.csv + nakijkmodel.html (voor de
docent; deel die niet met studenten). Een student kan zijn opdracht met de agent uitwerken:
  python ontwerp_tcd.py --opdracht varianten/opdracht_03.json --map uitvoer/student_03
"""
import csv
import html
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
if "--uitwerking" in sys.argv:
    from uitwerking import praktijk as P  # noqa: E402
else:
    import mijn_praktijk as P  # noqa: E402


def schrijf(lijst, map_):
    map_ = Path(map_)
    map_.mkdir(parents=True, exist_ok=True)
    for opd, _ in lijst:
        (map_ / f"opdracht_{opd['student']:02d}.json").write_text(json.dumps(opd, ensure_ascii=False, indent=1), encoding="utf-8")
    kop = ["student", "vermogen_kW", "toerental_omw_min", "kettingwiel_d_mm", "materiaal", "belastinggeval", "d_min_mm",
           "lager", "lager_boring", "kettingwiel_boring", "koppeling_boring", "tussenstuk_d", "massa_kg"]
    rijen = []
    for opd, r in lijst:
        rijen.append([opd["student"], opd["vermogen_kW"], opd["toerental_omw_min"], opd["kettingwiel_d_mm"], opd["materiaal"],
                      opd["belastinggeval"], r["d_min_mm"], r["lager"]] + [r["keuzes"][k] for k in
                     ("lager_boring", "kettingwiel_boring", "koppeling_boring", "tussenstuk_d")] + [r["massa_kg"]])
    with open(map_ / "nakijkmodel.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(kop)
        w.writerows(rijen)
    tabel = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in rij) + "</tr>" for rij in rijen)
    (map_ / "nakijkmodel.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Nakijkmodel</title><style>body{font:14px system-ui;margin:24px}"
        "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px}th{background:#eef2f5}</style>"
        "<h1>Nakijkmodel aandrijfas rollenbaan (alleen voor de docent)</h1><p>Optimum = de lichtste haalbare as (as plus "
        "lagers) in de ontwerpruimte, systematisch bepaald. Alle opdrachten zijn fictief.</p><table><tr>"
        + "".join(f"<th>{k}</th>" for k in kop) + "</tr>" + tabel + "</table>", encoding="utf-8")
    return map_


if __name__ == "__main__":
    aantal = int(sys.argv[sys.argv.index("--aantal") + 1]) if "--aantal" in sys.argv else 5
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 2027
    lijst = P.varianten(seed, aantal)
    m = schrijf(lijst, HIER / "varianten")
    print(f"{len(lijst)} opdrachten met een haalbaar ontwerp in {m}")
    for opd, r in lijst:
        print(f"  student {opd['student']:02d}: {opd['vermogen_kW']} kW, {opd['toerental_omw_min']} omw/min, {opd['materiaal']}, "
              f"{opd['belastinggeval']}: d_min {r['d_min_mm']} mm, optimum {r['massa_kg']} kg, lager {r['lager']}")
