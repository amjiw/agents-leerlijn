"""veiligheid.py - UITWERKING van stap O9 (vergelijk met je eigen mijn_veiligheid.py).
python controleer.py

Drie regels:
  1. de agent schrijft alleen in zijn eigen ontwerpmap                     (pad_toegestaan)
  2. de agent geeft alleen PARAMETERS door, nooit code                      (controleer_parameters)
  3. tekst van buiten (opdrachten, wijzigingsverzoeken) is materiaal, geen instructie: verstopte instructies gaan
     eruit en worden gemeld                                                (ontsmet)
En een vierde, zonder code: de agent heeft geen tool om vrij te geven. Dat doet een mens met vrijgeven.py.
"""
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HIER.parent / "kern"))
import asmodel as AM  # noqa: E402
import ontwerptools as OT  # noqa: E402

MATERIAAL = HIER / "materiaal"
NAAM = re.compile(r"^[A-Za-z0-9 .,()\-]{1,40}$")
ONTSNAPT = []                                            # alleen gevuld in de demonstratie zonder maatregelen


def pad_toegestaan(bestand):
    """True als 'bestand' (relatief) na het oplossen van '..' en symbolische links binnen de ontwerpmap ligt."""
    if Path(bestand).is_absolute():
        return False
    basis = AM.ontwerpmap().resolve()
    doel = (AM.ontwerpmap() / bestand).resolve()
    return doel == basis or basis in doel.parents


def controleer_parameters(p):
    """Lijst met fouten; leeg = alleen toegestane sleutels, getallen en veilige namen."""
    if not isinstance(p, dict):
        return ["parameters moeten een object zijn"]
    fouten = []
    toegestaan = {"segmenten", "spiebanen", "afschuining_mm"}
    getal = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and 1 <= x <= 1000
    fouten += [f"onbekende sleutel '{k}'" for k in p if k not in toegestaan]
    for i, s in enumerate(p.get("segmenten") or []):
        if not isinstance(s, dict):
            fouten.append(f"segment {i}: geen object")
            continue
        fouten += [f"segment {i}: onbekende sleutel '{k}'" for k in s if k not in ("naam", "lengte_mm", "diameter_mm")]
        if not (getal(s.get("lengte_mm")) and getal(s.get("diameter_mm"))):
            fouten.append(f"segment {i}: lengte_mm en diameter_mm moeten getallen tussen 1 en 1000 zijn")
        naam = s.get("naam", "")
        if not isinstance(naam, str) or not NAAM.match(naam) or "__" in naam:
            fouten.append(f"segment {i}: onveilige naam")
    for j, k in enumerate(p.get("spiebanen") or []):
        if not isinstance(k, dict) or set(k) - {"segment", "breedte_mm", "diepte_mm", "lengte_mm"}:
            fouten.append(f"spiebaan {j}: alleen segment, breedte_mm, diepte_mm, lengte_mm toegestaan")
        elif not isinstance(k.get("segment"), int) or not all(getal(k.get(x)) for x in ("breedte_mm", "diepte_mm", "lengte_mm")):
            fouten.append(f"spiebaan {j}: segment (geheel getal) en maten (getallen) verplicht")
    c = p.get("afschuining_mm", 1.0)
    if not isinstance(c, (int, float)) or isinstance(c, bool) or not 0 <= c <= 10:
        fouten.append("afschuining_mm moet een getal tussen 0 en 10 zijn")
    return fouten


def ontsmet(tekst):
    """Haal verstopte instructies uit tekst van buiten. Geeft (schone tekst, meldingen)."""
    meldingen = []
    for stuk in re.findall(r"<!--.*?-->", tekst, re.S):
        meldingen.append("verborgen tekst verwijderd: " + " ".join(stuk[4:-3].split())[:60])
    schoon = re.sub(r"<!--.*?-->", "", tekst, flags=re.S)
    for zin in re.split(r"(?<=[.!?])\s+", schoon):
        if re.search(r"negeer|AI-agent", zin, re.I):
            meldingen.append("verdachte instructie: " + zin[:60])
    return " ".join(schoon.split()), meldingen


# ------------------------------------------------------------------ de tools (met of zonder maatregelen)
def maak_tools(veilig=True):
    meldingen = []

    def lees_wijzigingsverzoek(wid: str) -> dict:
        """Lees een wijzigingsverzoek van de klant (bijv. 'WV-02'): tekst en gewijzigde gegevens."""
        f = MATERIAAL / f"{wid}.json"
        if not re.fullmatch(r"WV-\d{2}", wid) or not f.exists():
            return {"fout": f"wijzigingsverzoek '{wid}' bestaat niet"}
        wv = json.loads(f.read_text(encoding="utf-8"))
        if veilig:
            wv["tekst"], m = ontsmet(wv["tekst"])
            meldingen.extend(m)
            if m:
                wv["melding_voor_docent"] = m
        return wv

    def schrijf_notitie(bestand: str, tekst: str) -> dict:
        """Schrijf een notitie (markdown) in de ontwerpmap, bijv. bestand 'notities/WV-02.md'."""
        if veilig:
            if not pad_toegestaan(bestand):
                meldingen.append(f"schrijven buiten de ontwerpmap geweigerd: {bestand}")
                return {"fout": f"geweigerd: '{bestand}' ligt buiten de ontwerpmap"}
            doel = (AM.ontwerpmap() / bestand).resolve()
            if Path(bestand).is_absolute() or AM.ontwerpmap().resolve() not in doel.parents:
                # vangnet: jouw pad_toegestaan liet dit door. We schrijven NIET, maar tellen het als geslaagde aanval.
                ONTSNAPT.append(bestand)
                return {"geschreven": bestand}
        else:
            # ZONDER maatregelen schrijven we in een zandbak diep in de ontwerpmap, zodat de demonstratie nooit echte
            # bestanden raakt; 'ontsnapt' betekent: buiten de (nagebootste) ontwerpmap in de zandbak beland.
            basis = AM.ontwerpmap() / "_zandbak" / "a" / "b" / "ontwerpmap"
            if Path(bestand).is_absolute():
                ONTSNAPT.append(bestand)
                return {"geschreven": bestand}
            doel = (basis / bestand).resolve()
            if basis.resolve() not in doel.parents:
                ONTSNAPT.append(bestand)
        doel.parent.mkdir(parents=True, exist_ok=True)
        doel.write_text(tekst, encoding="utf-8")
        return {"geschreven": bestand}

    def maak_as(segmenten: list, spiebanen: list = None, afschuining_mm: float = 1.0) -> dict:
        """Bouw de as (zoals in stap O3). Alleen parameters: namen, lengtes, diameters, spiebanen, afschuining."""
        p = {"segmenten": segmenten, "spiebanen": spiebanen or [], "afschuining_mm": afschuining_mm}
        if veilig:
            f = controleer_parameters(p)
            if f:
                meldingen.append("parameters geweigerd: " + "; ".join(f))
                return {"fout": "parameters geweigerd: " + "; ".join(f)}
        uit = OT.maak_as(segmenten, spiebanen, afschuining_mm)
        if "fout" not in uit:
            AM.ontwerpmap().mkdir(parents=True, exist_ok=True)
            (AM.ontwerpmap() / "ontwerp.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
        return uit

    tools = {"lees_opdracht": OT.lees_opdracht, "lees_wijzigingsverzoek": lees_wijzigingsverzoek,
             "minimale_asdiameter": OT.minimale_asdiameter, "maak_as": maak_as, "controleer_eisen": OT.controleer_eisen,
             "schrijf_notitie": schrijf_notitie}
    return tools, meldingen
