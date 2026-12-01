"""tools.py - stap 3 (uitwerking): de gereedschapskist van de agent. Gewone Python-functies.

Elke tool geeft een dict terug. Bij een fout: {"fout": "..."} met een uitleg waarmee het MODEL zich kan
herstellen (welke namen of secties wel bestaan). De docstring is de handleiding voor het model: agent.py en
mcp_server.py sturen hem mee. Schrijf hem dus voor een lezer die alleen deze tekst ziet.
"""
import json
import math
import re
from pathlib import Path

MATERIAAL = Path(__file__).resolve().parents[2] / "materiaal"


def trekspanning(F_N: float, d_mm: float) -> dict:
    """Trekspanning in MPa van een ronde, massieve staaf: sigma = F / (pi * d^2 / 4). F_N in newton, d_mm in mm."""
    if d_mm <= 0 or F_N < 0:
        return {"fout": "d_mm moet groter zijn dan 0 en F_N mag niet negatief zijn"}
    A = math.pi * d_mm ** 2 / 4
    return {"spanning_MPa": round(F_N / A, 1), "A_mm2": round(A, 1)}


def afschuiving_pen(F_N: float, d_mm: float, sneden: int = 1) -> dict:
    """Gemiddelde schuifspanning in MPa in een ronde pen: tau = F / (sneden * pi * d^2 / 4).
    sneden = 1 (enkelsnedig) of 2 (dubbelsnedig, pen in een gaffel)."""
    if d_mm <= 0 or F_N < 0 or sneden not in (1, 2):
        return {"fout": "d_mm > 0, F_N >= 0 en sneden is 1 of 2"}
    A = sneden * math.pi * d_mm ** 2 / 4
    return {"spanning_MPa": round(F_N / A, 1), "A_mm2": round(A, 1)}


def materiaal(naam: str) -> dict:
    """Materiaalgegevens (vloeigrens, treksterkte, E-modulus, dichtheid) uit de materiaaltabel. naam bijv. 'S235JR'."""
    tabel = json.loads((MATERIAAL / "materialen.json").read_text(encoding="utf-8"))
    sleutel = next((k for k in tabel if k.lower() == naam.strip().lower()), None)
    if not sleutel or sleutel.startswith("_"):
        return {"fout": f"onbekend materiaal '{naam}'. Bekend: {', '.join(k for k in tabel if not k.startswith('_'))}"}
    return {"naam": sleutel, **tabel[sleutel], "bron": tabel["_bron"]}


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
