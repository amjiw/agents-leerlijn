"""nepontwerp.py - het NEPMODEL voor het ontwerpspoor (map ontwerpen/). Gewone code die zich gedraagt als een taalmodel.

  O1  rekenvraag       roept minimale_asdiameter aan en neemt de uitkomst over
  O2  parameterset     zet de omschrijving van een as om in JSON
  O3  ontwerpagent     opdracht lezen -> rekenen -> as maken -> eisen -> doorsnede -> tekening

Varianten:
  nep          doet het netjes
  nep-gokker   O1: slaat de tool over en verzint een getal (met de klassieke fout N·m in plaats van N·mm)
               O2: negeert 'van rechts naar links' en telt spiebaansegmenten vanaf 1
  nep-slordig  O3: eerste ontwerp heeft een te kort tussenstuk; leest de eisencontrole en verbetert het
"""
import json
import math
import re


def _getal(s):
    return float(s.replace(",", "."))


def _nl(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def _actie(tool, uitleg, **args):
    return f"Thought: {uitleg}\nAction: " + json.dumps({"tool": tool, "args": args}, ensure_ascii=False)


def _stappen(tekst):
    """[(toolnaam, waarneming), ...] uit het transcript."""
    namen = [json.loads(m).get("tool") for m in re.findall(r"Action: (\{.*\})", tekst)]
    obs = []
    for o in re.findall(r"Observation: (.*)", tekst):
        try:
            obs.append(json.loads(o))
        except ValueError:
            obs.append({"tekst": o})
    return list(zip(namen, obs))


def antwoord(model, systeem, tekst):
    if "PARAMETERSET" in systeem:
        return _parameterset(model, tekst)
    if "maak_as" in systeem:
        return _ontwerp(model, tekst)
    return _rekenvraag(model, tekst)


# ------------------------------------------------------------------ O1
def _waarden(tekst):
    pat = {"P_kW": r"P = (\d+(?:,\d+)?) kW", "n_omw_min": r"n = (\d+(?:,\d+)?) omw/min",
           "kettingwiel_d_mm": r"kettingwiel d = (\d+(?:,\d+)?) mm", "a_mm": r"a = (\d+(?:,\d+)?) mm",
           "L_mm": r"L = (\d+(?:,\d+)?) mm", "Re_MPa": r"Re = (\d+(?:,\d+)?) MPa", "veiligheid": r"S = (\d+(?:,\d+)?)"}
    uit = {}
    for k, p in pat.items():
        m = re.search(p, tekst)
        if m:
            uit[k] = _getal(m.group(1))
    return uit


def _rekenvraag(model, tekst):
    w = _waarden(tekst.split("Observation:")[0])
    if model == "nep-gokker":
        T = 9550 * w["P_kW"] / w["n_omw_min"]
        F = 2 * T * 1000 / w["kettingwiel_d_mm"]
        Mb = F * (w["L_mm"] - w["a_mm"]) / w["L_mm"] * w["a_mm"] / 1000
        Mv = math.sqrt(Mb ** 2 + 0.75 * T ** 2)
        d = (32 * Mv * w["veiligheid"] / (math.pi * w["Re_MPa"])) ** (1 / 3)     # N·m ingevuld waar N·mm hoort
        return f"Thought: dit reken ik snel zelf uit.\nFinal Answer: de minimale asdiameter is {_nl(d)} mm."
    st = _stappen(tekst)
    if not st:
        return _actie("minimale_asdiameter", "De asdiameter haal ik met de rekentool; ik reken niet zelf.", **w)
    o = st[-1][1]
    if "fout" in o:
        return f"Thought: de tool geeft een fout.\nFinal Answer: ik kan de diameter niet bepalen: {o['fout']}"
    return (f"Thought: de tool gaf de uitkomst.\nFinal Answer: de minimale asdiameter is {_nl(o['d_min_mm'])} mm "
            f"(Mb = {_nl(o['Mb_Nm'])} N·m, T = {_nl(o['T_Nm'])} N·m, Mv = {_nl(o['Mv_Nm'])} N·m).")


# ------------------------------------------------------------------ O2
REGEL = re.compile(r"^- (?P<naam>[^:]+): (?P<l>\d+(?:,\d+)?) mm lang, Ø(?P<d>\d+(?:,\d+)?)"
                   r"(?:, spiebaan (?P<b>\d+) × (?P<ll>\d+), diepte (?P<t>\d+(?:,\d+)?))?", re.M)


def _parameterset(model, tekst):
    regels = list(REGEL.finditer(tekst))
    if "van rechts naar links" in tekst and model != "nep-gokker":
        regels = regels[::-1]
    seg, spie = [], []
    for i, m in enumerate(regels):
        seg.append({"naam": m["naam"].strip(), "lengte_mm": _getal(m["l"]), "diameter_mm": _getal(m["d"])})
        if m["b"]:
            spie.append({"segment": i + (1 if model == "nep-gokker" else 0), "breedte_mm": _getal(m["b"]),
                         "diepte_mm": _getal(m["t"]), "lengte_mm": _getal(m["ll"])})
    c = re.search(r"afschuining (\d+(?:,\d+)?) mm", tekst)
    p = {"segmenten": seg, "spiebanen": spie, "afschuining_mm": _getal(c.group(1)) if c else 1.0}
    return "```json\n" + json.dumps(p, ensure_ascii=False, indent=1) + "\n```"


# ------------------------------------------------------------------ O3
def _ontwerpvoorstel(opd, d_min, slordig=False):
    """Zo zou een constructeur de as indelen: zittingen = boring, schouder 3 mm boven het kettingwiel,
    tussenstuk dikker dan het lager maar dunner dan het kettingwiel (dan schuift het wiel erover)."""
    boring = {c["soort"]: c.get("boring_mm") for c in opd["componenten"]}
    seg, spie = [], []
    for i, c in enumerate(opd["componenten"]):
        if "boring_mm" in c:
            d = c["boring_mm"]
        elif c["soort"] == "schouder":
            d = boring["kettingwiel"] + 3
        else:
            d = max(boring["lager"] + 2, math.ceil(d_min))
        lengte = c["lengte_mm"] - (10 if slordig and c["soort"] == "tussenstuk" else 0)
        seg.append({"naam": c["naam"], "lengte_mm": lengte, "diameter_mm": d})
        if "spie" in c:
            spie.append({"segment": i, **c["spie"]})
    return {"segmenten": seg, "spiebanen": spie, "afschuining_mm": 1.0}


def _ontwerp(model, tekst):
    st = _stappen(tekst)
    gedaan = [n for n, _ in st]
    laatste = dict(st)                                     # per tool de laatste waarneming
    if "lees_opdracht" not in gedaan:
        return _actie("lees_opdracht", "Eerst de opdracht en de eisen lezen.")
    opd = laatste["lees_opdracht"]
    if "minimale_asdiameter" not in gedaan:
        return _actie("minimale_asdiameter", "De minimale diameter haal ik uit de rekentool.",
                      P_kW=opd["vermogen_kW"], n_omw_min=opd["toerental_omw_min"], kettingwiel_d_mm=opd["kettingwiel_d_mm"],
                      a_mm=opd["kettingwiel_a_mm"], L_mm=opd["lagerafstand_mm"],
                      Re_MPa=opd["materiaal"]["vloeigrens_MPa"], veiligheid=opd["veiligheid"])
    d_min = laatste["minimale_asdiameter"]["d_min_mm"]
    if "maak_as" not in gedaan:
        p = _ontwerpvoorstel(opd, d_min, slordig=model == "nep-slordig")
        return _actie("maak_as", f"Indeling volgens de componenten; elke diameter minstens {_nl(d_min)} mm.", **p)
    if gedaan[-1] == "maak_as":
        return _actie("controleer_eisen", "Voldoet dit ontwerp aan de eisen?")
    eisen = laatste.get("controleer_eisen", {}).get("eisen", [])
    mislukt = [e for e in eisen if not e["ok"]]
    if gedaan[-1] == "controleer_eisen" and mislukt:
        if gedaan.count("maak_as") >= 3:
            return "Thought: het lukt niet.\nFinal Answer: het ontwerp voldoet niet: " + "; ".join(e["toelichting"] for e in mislukt)
        p = _ontwerpvoorstel(opd, d_min)
        return _actie("maak_as", "Eis " + ", ".join(e["id"] for e in mislukt) + " voldoet niet; ik pas de lengtes aan.", **p)
    if "doorsnede" not in gedaan:
        x = laatste["maak_as"]["kettingwiel_x_mm"]
        return _actie("doorsnede", "Spanning onder het kettingwiel, waar de spiebaan de as verzwakt.", x_mm=x)
    if "maak_tekening" not in gedaan:
        return _actie("maak_tekening", "Nu de werktekening, met maatcontrole.")
    m, ds, tk = laatste["maak_as"], laatste["doorsnede"], laatste["maak_tekening"]
    if "fout" in tk:
        return f"Thought: de tekening is niet goed.\nFinal Answer: de tekening is afgekeurd: {tk['fout']}"
    return ("Thought: alles is gecontroleerd.\nFinal Answer: ontwerp klaar. "
            f"d_min = {_nl(d_min)} mm; as van {_nl(m['lengte_mm'], 0)} mm en {_nl(m['massa_kg'], 2)} kg; "
            f"eisen: {sum(e['ok'] for e in eisen)} van {len(eisen)} voldoen; "
            f"spanning onder het kettingwiel {_nl(ds.get('sigma_v_MPa', 0))} MPa (toelaatbaar {_nl(ds.get('toelaatbaar_MPa', 0))} MPa); "
            f"tekening met {tk.get('maten_gecontroleerd', 0)} gecontroleerde maten.")
