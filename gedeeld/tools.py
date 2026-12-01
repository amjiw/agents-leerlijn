"""tools.py - de gereedschapskist uit stap 3, aangevuld met toelaatbare_spanning (de eigen tool uit stap 3) en
zoek_kennis (stap 4). Vanaf stap 4 staat hij hier, zodat elke stap dezelfde tools gebruikt.

Welk TCD lees_tcd leest, zet je met kies_tcd(pad). Welke kennismodule zoek_kennis gebruikt, zet je met
kies_kennis(module): in stap 4 is dat jouw mijn_kennis.py.
"""
import inspect
import json
import math
from pathlib import Path

MATERIAAL = Path(__file__).resolve().parents[1] / "materiaal"
_TCD = {"pad": MATERIAAL / "tcd_ophangoog.md"}
_KENNIS = {"module": None}


def kies_tcd(pad):
    _TCD["pad"] = Path(pad)


def kies_kennis(module):
    _KENNIS["module"] = module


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
    sleutel = next((k for k in tabel if k.lower() == str(naam).strip().lower() and not k.startswith("_")), None)
    if not sleutel:
        return {"fout": f"onbekend materiaal '{naam}'. Bekend: {', '.join(k for k in tabel if not k.startswith('_'))}"}
    return {"naam": sleutel, **tabel[sleutel], "bron": tabel["_bron"]}


def toelaatbare_spanning(Re_MPa: float, veiligheid: float, soort: str = "trek") -> dict:
    """Toelaatbare spanning in MPa: trek = Re / veiligheid, afschuiving = 0,58 * Re / veiligheid (Von Mises)."""
    if Re_MPa <= 0 or veiligheid < 1 or soort not in ("trek", "afschuiving"):
        return {"fout": "Re_MPa > 0, veiligheid >= 1 en soort is 'trek' of 'afschuiving'"}
    f = 1.0 if soort == "trek" else 0.58
    return {"toelaatbaar_MPa": round(f * Re_MPa / veiligheid, 1), "soort": soort}


def lees_tcd(sectie: str) -> dict:
    """Lees één sectie van het TCD, bijv. sectie '3'. Met sectie 'inhoud' krijg je de lijst met secties."""
    import re
    tekst = _TCD["pad"].read_text(encoding="utf-8")
    delen = re.split(r"^## ", tekst, flags=re.M)[1:]
    secties = {d.split(" ", 1)[0]: "## " + d.strip() for d in delen}
    if str(sectie).strip().lower() == "inhoud":
        return {"secties": [d.splitlines()[0] for d in delen]}
    nr = str(sectie).strip().split()[0].rstrip(".")
    if nr not in secties:
        return {"fout": f"sectie '{sectie}' bestaat niet. Kies uit: {', '.join(secties)}"}
    return {"sectie": nr, "tekst": secties[nr]}


def zoek_kennis(vraag: str, bron: str = "") -> dict:
    """Zoek in de kennisbank (rubric, richtlijn berekeningen, opdracht) de passages die bij de vraag passen.
    bron (optioneel) beperkt het zoeken tot één document, bijv. 'rubric'."""
    if _KENNIS["module"] is None:
        return {"fout": "geen kennisbank ingesteld"}
    return {"passages": _KENNIS["module"].zoek(vraag, bron=bron or None)}


TOOLS = {f.__name__: f for f in (trekspanning, afschuiving_pen, materiaal, toelaatbare_spanning, lees_tcd, zoek_kennis)}


def toollijst(tools=None):
    regels = []
    for naam, f in (tools or TOOLS).items():
        uitleg = " ".join((inspect.getdoc(f) or "").split())
        regels.append(f"- {naam}{inspect.signature(f)}: {uitleg}".replace(" -> dict", ""))
    return "\n".join(regels)
