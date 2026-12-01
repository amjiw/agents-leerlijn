"""mijn_tools.py - stap 3: de gereedschapskist van je agent. Vul TODO 1 en 2 in; draai daarna  python controleer.py

Elke tool geeft een dict terug. Bij een fout: {"fout": "..."} met een uitleg waarmee het MODEL zich kan
herstellen (welke namen of secties wel bestaan). De docstring is de handleiding voor het model: agent.py en
mcp_server.py sturen hem mee. Schrijf hem dus voor een lezer die alleen deze tekst ziet.
"""
import json
import math
import re
from pathlib import Path

MATERIAAL = Path(__file__).resolve().parents[1] / "materiaal"


def trekspanning(F_N: float, d_mm: float) -> dict:
    """Trekspanning in MPa van een ronde, massieve staaf: sigma = F / (pi * d^2 / 4). F_N in newton, d_mm in mm."""
    if d_mm <= 0 or F_N < 0:
        return {"fout": "d_mm moet groter zijn dan 0 en F_N mag niet negatief zijn"}
    A = math.pi * d_mm ** 2 / 4
    return {"spanning_MPa": round(F_N / A, 1), "A_mm2": round(A, 1)}


def afschuiving_pen(F_N: float, d_mm: float, sneden: int = 1) -> dict:
    """Gemiddelde schuifspanning in MPa in een ronde pen: tau = F / (sneden * pi * d^2 / 4).
    sneden = 1 (enkelsnedig) of 2 (dubbelsnedig, pen in een gaffel)."""
    # TODO 1: net als trekspanning, maar het oppervlak telt 'sneden' keer mee. Geef {"spanning_MPa", "A_mm2"} terug,
    #         en een {"fout": ...} bij d_mm <= 0, F_N < 0 of sneden anders dan 1 of 2.
    return {"fout": "TODO 1: afschuiving_pen is nog niet gemaakt"}


def materiaal(naam: str) -> dict:
    """Materiaalgegevens (vloeigrens, treksterkte, E-modulus, dichtheid) uit de materiaaltabel. naam bijv. 'S235JR'."""
    tabel = json.loads((MATERIAAL / "materialen.json").read_text(encoding="utf-8"))
    # TODO 2: zoek 'naam' op in de tabel (hoofdletters maken niet uit; sla de sleutel '_bron' over).
    #         Gevonden: geef {"naam": ..., plus alle gegevens uit de tabel, "bron": tabel["_bron"]} terug.
    #         Niet gevonden: {"fout": "onbekend materiaal '...'. Bekend: S235JR, S355J2, ..."}, zodat het model
    #         ziet welke namen wel bestaan en zich kan herstellen.
    return {"fout": "TODO 2: materiaal is nog niet gemaakt"}


def lees_tcd(sectie: str) -> dict:
    """Lees één sectie van het TCD, bijv. sectie '3'. Met sectie 'inhoud' krijg je de lijst met secties."""
    tekst = (MATERIAAL / "tcd_ophangoog.md").read_text(encoding="utf-8")
    delen = re.split(r"^## ", tekst, flags=re.M)[1:]
    secties = {d.split(" ", 1)[0]: "## " + d.strip() for d in delen}
    if sectie.strip().lower() == "inhoud":
        return {"secties": [d.splitlines()[0] for d in delen]}
    nr = sectie.strip().split()[0].rstrip(".")
    if nr not in secties:
        return {"fout": f"sectie '{sectie}' bestaat niet. Kies uit: {', '.join(secties)}"}
    return {"sectie": nr, "tekst": secties[nr]}


TOOLS = {f.__name__: f for f in (trekspanning, afschuiving_pen, materiaal, lees_tcd)}
