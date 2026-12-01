"""tcd.py - de ontwerpmap en het TCD dat bij elke stap van het ontwerpspoor groeit.

De ontwerpmap (standaard ontwerpen/mijn_ontwerp/) bevat:
  ontwerp.json        de huidige parameters van de as
  as.stl, net.json    het 3D-model (net.json is voor de viewer)
  tekening.svg        de werktekening
  secties/<nr>.json   de hoofdstukken van het TCD, elk met de stap die hem schreef
  tcd.html            het TCD zelf: bouw() zet alle secties samen, met de 3D-viewer erin
Andere map? Zet de omgevingsvariabele ONTWERPMAP.
"""
import datetime
import html
import json
import os
from pathlib import Path

import asmodel as AM
import tekening as TK

KERN = Path(__file__).resolve().parent
HOOFDSTUKKEN = [("1", "Opdracht en eisen", "O1"), ("2", "Belastingen en sterkteberekening", "O1"),
                ("3", "3D-model en werktekening", "O0 / O3"), ("4", "Lager-, materiaal- en spiekeuze", "O4"),
                ("5", "Revisies", "O5"), ("6", "Belastinggevallen en FEM-controle", "O6"),
                ("7", "Tekeningcontrole", "O7"), ("8", "Optimalisatie", "O8"), ("9", "Vrijgave", "O9"),
                ("10", "Verantwoording en kosten", "O10")]


def map_():
    m = AM.ontwerpmap()
    (m / "secties").mkdir(parents=True, exist_ok=True)
    return m


def nl(x, n=1):
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",") if isinstance(x, (int, float)) else str(x)


def schrijf_sectie(nr, inhoud_html, stap, ai=False):
    titel = dict((h[0], h[1]) for h in HOOFDSTUKKEN)[nr]
    d = {"nr": nr, "titel": titel, "html": inhoud_html, "stap": stap, "ai": ai,
         "tijd": datetime.datetime.now().isoformat(timespec="seconds")}
    (map_() / "secties" / f"{nr}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def lees_sectie(nr):
    f = map_() / "secties" / f"{nr}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def bewaar_ontwerp(p, d_min=None, titel=None, tekeningnr=None, schaal=None, stempel=True):
    """Schrijf parameters, 3D-net, STL en tekening naar de ontwerpmap. Geeft massa en maatcontrole terug.
    titel/tekeningnr standaard uit de opdracht; schaal None = automatisch; stempel zie tekening.teken."""
    opd = AM.opdracht()
    m = map_()
    (m / "ontwerp.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    nt = AM.net(p)
    (m / "net.json").write_text(json.dumps(nt), encoding="utf-8")
    AM.stl(p, m / "as.stl")
    svg, maten = TK.teken(p, opd["naam"] if titel is None else titel, opd["tekeningnr"] if tekeningnr is None else tekeningnr,
                          opd["materiaal"], d_min, schaal, stempel)
    (m / "tekening.svg").write_text(svg, encoding="utf-8")
    dichtheid = AM.materialen()[opd["materiaal"]]["dichtheid_kg_m3"]
    return {"massa": AM.massa(p, dichtheid), "maatcontrole": TK.maatcontrole(p, maten, nt), "map": str(m)}


def tabel(kop, rijen):
    h = "".join(f"<th>{html.escape(str(k))}</th>" for k in kop)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in rij) + "</tr>" for rij in rijen)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>"


# ------------------------------------------------------------------ standaardsecties
def sectie_opdracht(opd=None):
    opd = opd or AM.opdracht()
    rijen = [(html.escape(c["naam"]), html.escape(c["uitleg"])) for c in opd["componenten"]]
    eisen = "".join(f"<li><b>{e['id']}</b> {html.escape(e['tekst'])}</li>" for e in opd["eisen"])
    return (f"<p>{html.escape(opd['omschrijving'])}</p>"
            f"<p>Vermogen {nl(opd['vermogen_kW'])} kW bij {opd['toerental_omw_min']} omw/min; kettingwiel Ø{opd['kettingwiel_d_mm']} mm; "
            f"materiaal {opd['materiaal']}; veiligheidsfactor {nl(opd['veiligheid'])}.</p>"
            + tabel(["Onderdeel op de as", "Gegeven"], rijen) + f"<ul>{eisen}</ul>")


def sectie_berekening(r, opd=None):
    """r = uitkomst van de rekentool (minimale_asdiameter). Alle getallen komen uit de tool, niet uit het model."""
    opd = opd or AM.opdracht()
    Re = AM.materialen()[opd["materiaal"]]["vloeigrens_MPa"]
    rijen = [("Koppel", "T = 9550 · P / n", f"{nl(r['T_Nm'])} N·m"),
             ("Kettingkracht", "F = 2 · T / d<sub>kettingwiel</sub>", f"{nl(r['F_N'], 0)} N"),
             ("Lagerreacties", "R<sub>A</sub> = F · (L − a) / L,  R<sub>B</sub> = F · a / L", f"{nl(r['RA_N'], 0)} N en {nl(r['RB_N'], 0)} N"),
             ("Buigend moment onder het kettingwiel", "M<sub>b</sub> = R<sub>A</sub> · a", f"{nl(r['Mb_Nm'])} N·m"),
             ("Equivalent moment (von Mises)", "M<sub>v</sub> = √(M<sub>b</sub>² + 0,75 · T²)", f"{nl(r['Mv_Nm'])} N·m"),
             ("Minimale asdiameter", f"d = ∛(32 · M<sub>v</sub> · S / (π · R<sub>e</sub>)), R<sub>e</sub> = {Re} MPa, S = {nl(opd['veiligheid'])}",
              f"<b>{nl(r['d_min_mm'])} mm</b>")]
    return (tabel(["Grootheid", "Formule", "Uitkomst"], rijen)
            + "<p class='klein'>Alle uitkomsten komen uit de rekentool <code>minimale_asdiameter</code>; het taalmodel koos "
              "alleen de invoer. Statische toets: kerven en wisselende buiging (vermoeiing) volgen in hoofdstuk 6.</p>")


def sectie_model(p, uitkomst, eisen_lijst=None):
    m = uitkomst["massa"]
    mc = uitkomst["maatcontrole"]
    goed = sum(r["ok"] for r in mc)
    seg = tabel(["#", "Segment", "Lengte (mm)", "Ø (mm)"],
                [(i, html.escape(s.get("naam", "")), nl(s["lengte_mm"], 0), nl(s["diameter_mm"], 0)) for i, s in enumerate(p["segmenten"])])
    eis = ""
    if eisen_lijst:
        eis = tabel(["Eis", "Voldoet", "Toelichting"], [(e["id"], "ja" if e["ok"] else "<b class='rood'>nee</b>", html.escape(e["toelichting"]))
                                                       for e in eisen_lijst])
    return (f"<p>Massa {nl(m['massa_kg'], 2)} kg, volume {nl(m['volume_cm3'])} cm³, lengte {nl(m['lengte_mm'], 0)} mm "
            f"(afschuining {nl(p.get('afschuining_mm', 1))} × 45°). Draai het model met de muis.</p>"
            "<div class='viewer' data-net='net.json'></div>" + seg + eis
            + f"<h3>Werktekening</h3><div class='tekening'>{{{{TEKENING}}}}</div>"
            + f"<p class='klein'>Maatcontrole: {goed} van {len(mc)} maten op de tekening teruggemeten in het 3D-model en gelijk. "
              "Bestanden in de ontwerpmap: as.stl, tekening.svg, ontwerp.json.</p>")


# ------------------------------------------------------------------ het TCD als één HTML-bestand
CSS = """body{font:15px/1.55 system-ui,Segoe UI,Arial,sans-serif;color:#1b2329;background:#fbfbfa;margin:0}
main{max-width:980px;margin:0 auto;padding:24px 16px 60px}h1{font-size:26px;margin:0 0 4px}h2{margin-top:36px;border-bottom:2px solid #1f5f8b;padding-bottom:4px}
table{border-collapse:collapse;margin:10px 0;width:100%;font-size:14px}th,td{border:1px solid #d5dbe0;padding:5px 8px;text-align:left;vertical-align:top}
th{background:#eef2f5}.klein{font-size:13px;color:#56636d}.rood{color:#b42318}.leeg{color:#8a969e;font-style:italic}
.viewer{height:340px;border:1px solid #d5dbe0;border-radius:6px;margin:10px 0}.tekening svg{width:100%;height:auto;border:1px solid #d5dbe0}
.ai{display:inline-block;font-size:12px;background:#fff4e5;border:1px solid #f0b46b;border-radius:4px;padding:1px 6px;margin-left:8px;vertical-align:middle}
.status td:first-child{width:40px}.banner{background:#fff4e5;border:1px solid #f0b46b;border-radius:6px;padding:8px 12px;font-size:14px}"""


def bouw(titel=None):
    """Zet alle secties samen tot tcd.html in de ontwerpmap. Lege hoofdstukken staan erin met de stap die ze vult."""
    m = map_()
    opd = AM.opdracht()
    titel = titel or f"TCD {opd['naam']}"
    delen, status = [], []
    for nr, kop, stap in HOOFDSTUKKEN:
        s = lees_sectie(nr)
        status.append((nr, html.escape(kop), f"gevuld in {s['stap']}" if s else f"<span class='leeg'>nog leeg (stap {stap})</span>"))
        if s:
            inhoud = s["html"]
            if "{{TEKENING}}" in inhoud:
                svg = (m / "tekening.svg").read_text(encoding="utf-8") if (m / "tekening.svg").exists() else "(nog geen tekening)"
                inhoud = inhoud.replace("{{TEKENING}}", svg)
            label = "<span class='ai'>concept, gemaakt met een AI-agent</span>" if s["ai"] else ""
            delen.append(f"<h2 id='h{nr}'>{nr}. {html.escape(kop)}{label}</h2>{inhoud}<p class='klein'>Geschreven in stap {s['stap']} op {s['tijd'].replace('T', ' ')}.</p>")
    net = (m / "net.json").read_text(encoding="utf-8") if (m / "net.json").exists() else "null"
    three = "".join((KERN / "vendor" / f).read_text(encoding="utf-8") for f in ("three.r128.min.js", "OrbitControls.r128.js"))
    viewer = (KERN / "viewer.js").read_text(encoding="utf-8")
    pagina = (f"<!doctype html><html lang='nl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
              f"<title>{html.escape(titel)}</title><style>{CSS}</style></head><body><main><h1>{html.escape(titel)}</h1>"
              f"<p class='banner'>Dit TCD is gegenereerd met het ontwerpspoor van de agents-leerlijn (fictieve opdracht, lesgebruik). "
              f"Onderdelen met het label <i>concept</i> zijn door een AI-agent gemaakt en nog niet door een mens vrijgegeven.</p>"
              + tabel(["#", "Hoofdstuk", "Status"], status).replace("<table>", "<table class='status'>")
              + "".join(delen)
              + f"</main><script>{three}</script><script>{viewer}</script><script>const NET={net};"
                "document.querySelectorAll('.viewer').forEach(el=>{if(NET){maakViewer(el).zet(NET)}else{el.textContent='(nog geen 3D-model)'}});</script></body></html>")
    (m / "tcd.html").write_text(pagina, encoding="utf-8")
    return m / "tcd.html"
