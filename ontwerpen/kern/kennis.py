"""kennis.py - de kennisbank van het ontwerpspoor (referentie; in stap O4 bouw je kies_lager en kies_spie zelf).

Bronnen in kern/kennis/: ontwerpregels.md (passages met een kop), lagers.json, spieen.json, componenten.json en de
materiaaltabel uit materiaal/. Elk antwoord noemt zijn bron, zodat het TCD kan verwijzen.
"""
import json
import re
from pathlib import Path

KENNIS = Path(__file__).resolve().parent / "kennis"


def _json(naam):
    return json.loads((KENNIS / naam).read_text(encoding="utf-8"))


def passages():
    tekst = (KENNIS / "ontwerpregels.md").read_text(encoding="utf-8")
    uit = []
    for deel in re.split(r"^## ", tekst, flags=re.M)[1:]:
        kop, _, body = deel.partition("\n")
        uit.append({"kop": kop.strip(), "tekst": " ".join(body.split()), "bron": "ontwerpregels.md, § " + kop.strip()})
    return uit


def zoek(vraag, n=2):
    """De n passages met de meeste woorden uit de vraag (woorden van 4+ letters, zonder hoofdletters)."""
    woorden = {w for w in re.findall(r"\w{4,}", vraag.lower())}
    score = []
    for p in passages():
        tekst = (p["kop"] + " " + p["tekst"]).lower()
        score.append((sum(tekst.count(w) for w in woorden), p))
    score.sort(key=lambda s: -s[0])
    return [p for s, p in score[:n] if s > 0]


def levensduur_h(C_kN, P_N, n_omw_min):
    return (C_kN * 1000 / P_N) ** 3 * 1e6 / (60 * n_omw_min)


def kies_lager(boring_mm, P_N, n_omw_min, L10h_eis):
    lagers = _json("lagers.json")
    kandidaten = sorted((l for l in lagers["lagers"] if l["d"] == boring_mm), key=lambda l: l["massa_kg"])
    if not kandidaten:
        return {"fout": f"geen lager met boring {boring_mm} mm. Boringen: {sorted({l['d'] for l in lagers['lagers']})}"}
    getoetst = [{"type": l["type"], "C_kN": l["C_kN"], "L10h": round(levensduur_h(l["C_kN"], P_N, n_omw_min))} for l in kandidaten]
    for l, g in zip(kandidaten, getoetst):
        if g["L10h"] >= L10h_eis:
            return {"lager": l["type"], "D_mm": l["D"], "B_mm": l["B"], "C_kN": l["C_kN"], "L10h": g["L10h"],
                    "eis_h": L10h_eis, "getoetst": getoetst, "bron": lagers["_bron"]}
    return {"fout": f"geen lager met boring {boring_mm} mm haalt {L10h_eis} h", "getoetst": getoetst}


def kies_spie(d_mm):
    t = _json("spieen.json")
    for s in t["spieen"]:
        if s["d_van"] < d_mm <= s["d_tot"]:
            return {"d_mm": d_mm, "b_mm": s["b"], "h_mm": s["h"], "t1_mm": s["t1"], "bron": t["_bron"]}
    return {"fout": f"asdiameter {d_mm} mm valt buiten de tabel ({t['spieen'][0]['d_van']} < d <= {t['spieen'][-1]['d_tot']} mm)"}


def materiaal(naam):
    tabel = json.loads((KENNIS.parents[2] / "materiaal" / "materialen.json").read_text(encoding="utf-8"))
    for k, v in tabel.items():
        if k.lower() == naam.lower() and not k.startswith("_"):
            return {"naam": k, **v, "bron": "materialen.json: " + tabel["_bron"]}
    return {"fout": f"onbekend materiaal '{naam}'. Bekend: {', '.join(k for k in tabel if not k.startswith('_'))}"}


def componenten():
    return _json("componenten.json")
