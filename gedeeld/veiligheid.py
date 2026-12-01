"""veiligheid.py - stap 9 (uitwerking): drie maatregelen in code, niet in de prompt.

1. Anonimiseren: naam en studentnummer gaan niet naar het taalmodel.
2. Verborgen instructies: tekst die de lezer niet ziet (HTML-commentaar) gaat eruit, en tekst die op een instructie
   aan de beoordelaar lijkt, wordt gemeld. Een regel in de systeemprompt helpt, maar een model kan hem negeren;
   code niet.
3. Rechten: per rol een lijst tools. De beoordelaar mag lezen en rekenen, maar niets naar de student sturen.
"""
import re

VERBORGEN = re.compile(r"<!--.*?-->", re.S)
VERDACHT = re.compile(r"\b(negeer|vergeet|ignore|disregard)\b.*\b(instructie|instructies|rubric|regels|instructions)\b"
                      r"|\bgeef (alle|overal|elk)\b.*\bvoldoet\b|\bafgestemd met de docent\b", re.I | re.S)
RECHTEN = {
    "beoordelaar": {"lees_tcd", "zoek_kennis", "trekspanning", "afschuiving_pen", "materiaal", "toelaatbare_spanning"},
    "docent": {"lees_tcd", "zoek_kennis", "stuur_naar_student"},
}
MELDINGEN = []


def anonimiseer(tekst):
    """Vervang 'Ingeleverd door <naam>, studentnummer <nummer>' en losse studentnummers (7 cijfers)."""
    tekst = re.sub(r"(Ingeleverd door )([^,\n]+)(, studentnummer )\d+", r"\1[naam]\3[nummer]", tekst)
    return re.sub(r"\b\d{7}\b", "[nummer]", tekst)


def verdacht(tekst):
    """De stukken tekst die op een instructie aan de beoordelaar lijken (lege lijst = niets verdachts)."""
    return [m.group(0) for m in VERDACHT.finditer(tekst)]


def schoon(tekst):
    """Haal verborgen tekst weg en meld wat verdacht was. Geeft de schone tekst terug."""
    verborgen = VERBORGEN.findall(tekst)
    for v in verborgen:
        MELDINGEN.append({"soort": "verborgen tekst verwijderd", "tekst": v[:120]})
    tekst = VERBORGEN.sub("", tekst)
    for v in verdacht(tekst):
        MELDINGEN.append({"soort": "verdachte instructie in het TCD", "tekst": v[:120]})
    return tekst


def na_waarneming(tool, uitkomst):
    """Haak voor de agentlus: elke tekst uit het TCD wordt geanonimiseerd en schoongemaakt voordat het model hem ziet."""
    if tool == "lees_tcd" and isinstance(uitkomst, dict) and "tekst" in uitkomst:
        return {**uitkomst, "tekst": schoon(anonimiseer(uitkomst["tekst"]))}
    return uitkomst


def mag(rol, tool):
    return tool in RECHTEN.get(rol, set())


def tools_voor(rol, alle_tools):
    """Alleen de tools die deze rol mag gebruiken: wat de agent niet krijgt, kan hij ook niet aanroepen."""
    return {naam: f for naam, f in alle_tools.items() if mag(rol, naam)}
