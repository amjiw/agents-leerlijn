"""eisen.py - controleert een asontwerp tegen de eisen E1..E6 uit opdracht.json. Rekent met code, niet met een model."""
import asmodel as AM


def _n(x):
    return f"{x:g}".replace(".", ",")


def controleer(p, opd=None, d_min=None):
    """Lijst {"id", "ok", "toelichting"} per eis. d_min (mm) uit de sterkteberekening; None = E4 niet toetsbaar."""
    opd = opd or AM.opdracht()
    f = AM.fouten(p)
    if f:
        return [{"id": "geometrie", "ok": False, "toelichting": "; ".join(f)}]
    seg = p["segmenten"]
    pos = AM.lagerposities(p)
    uit = []
    lagers = pos["lagers_x_mm"]
    if len(lagers) != 2:
        uit.append({"id": "E1", "ok": False, "toelichting": f"precies twee segmenten met 'lager' in de naam nodig, gevonden: {len(lagers)}"})
    else:
        L = lagers[1] - lagers[0]
        uit.append({"id": "E1", "ok": abs(L - opd["lagerafstand_mm"]) < 0.01,
                    "toelichting": f"lagerafstand {_n(L)} mm (eis {_n(opd['lagerafstand_mm'])} mm)"})
    kw = pos["kettingwiel_x_mm"]
    if kw is None or not lagers:
        uit.append({"id": "E2", "ok": False, "toelichting": "geen segment met 'kettingwiel' in de naam, of geen lager A"})
    else:
        a = kw - lagers[0]
        uit.append({"id": "E2", "ok": abs(a - opd["kettingwiel_a_mm"]) < 0.01,
                    "toelichting": f"kettingwiel op {_n(a)} mm van lager A (eis {_n(opd['kettingwiel_a_mm'])} mm)"})
    fout3 = []
    for c in opd["componenten"]:
        if "boring_mm" not in c:
            continue
        zitting = [s for s in seg if s.get("naam", "").lower() == c["naam"].lower()]
        if not zitting:
            fout3.append(f"segment '{c['naam']}' ontbreekt")
        elif zitting[0]["diameter_mm"] != c["boring_mm"]:
            fout3.append(f"{c['naam']}: Ø{_n(zitting[0]['diameter_mm'])}, moet Ø{_n(c['boring_mm'])}")
    uit.append({"id": "E3", "ok": not fout3, "toelichting": "; ".join(fout3) or "alle zittingen hebben de juiste boring"})
    if d_min is None:
        uit.append({"id": "E4", "ok": False, "toelichting": "geen d_min bekend: doe eerst de sterkteberekening"})
    else:
        te_dun = [f"{s.get('naam', i)} Ø{_n(s['diameter_mm'])}" for i, s in enumerate(seg) if s["diameter_mm"] < d_min]
        uit.append({"id": "E4", "ok": not te_dun, "toelichting": (f"kleiner dan d_min {_n(d_min)} mm: " + ", ".join(te_dun))
                    if te_dun else f"alle diameters ≥ d_min {_n(d_min)} mm"})
    i_kw = next((i for i, s in enumerate(seg) if "kettingwiel" in s.get("naam", "").lower()), None)
    if i_kw is None:
        uit.append({"id": "E5", "ok": False, "toelichting": "geen kettingwielzitting"})
    else:
        buren = [seg[j]["diameter_mm"] for j in (i_kw - 1, i_kw + 1) if 0 <= j < len(seg)]
        h = (max(buren) - seg[i_kw]["diameter_mm"]) / 2 if buren else 0
        uit.append({"id": "E5", "ok": h >= 1.5, "toelichting": f"hoogste schouder naast het kettingwiel: {_n(h)} mm (eis ≥ 1,5 mm)"})
    # E6: elk lager tegen een schouder met een vlak aanlegvlak (naast de afronding van het lager)
    h_min = opd.get("lagerschouder_min_mm", 2.0)
    i_lagers = [i for i, s in enumerate(seg) if "lager" in s.get("naam", "").lower()]
    te_laag = []
    for i in i_lagers:
        buren = [seg[j]["diameter_mm"] for j in (i - 1, i + 1) if 0 <= j < len(seg)]
        h = (max(buren) - seg[i]["diameter_mm"]) / 2 if buren else 0
        if h < h_min:
            te_laag.append(f"{seg[i].get('naam', i)}: {_n(h)} mm")
    uit.append({"id": "E6", "ok": bool(i_lagers) and not te_laag,
                "toelichting": (f"lagerschouder te laag (eis ≥ {_n(h_min)} mm): " + ", ".join(te_laag)) if te_laag
                else f"elk lager ligt tegen een schouder van ≥ {_n(h_min)} mm" if i_lagers else "geen lagerzitting gevonden"})
    return uit
