"""verificatie.py - stap 6 (uitwerking): de verificateur en de docentpoort.

De beoordelaar (stap 4) schrijft een concept. De verificateur zoekt elk getal uit elk punt terug in de
waarnemingen van die run: de tooluitkomsten en de gelezen TCD-tekst. Staat een getal nergens, dan is het verzonnen
en gaat het punt eruit. Dit is een codecheck: goedkoop, altijd hetzelfde en uitlegbaar. Een tweede taalmodel als
verificateur zet je pas in als het aantoonbaar meer vindt (meet dat in stap 8).
"""
import re

GETAL = re.compile(r"(?<![A-Za-z0-9.,])(\d+(?:[.,]\d+)?)")


def getallen(tekst):
    """Alle getallen in een tekst als float, maar niet de cijfers in codes als R1, E2 of S235JR."""
    return {float(g.replace(",", ".")) for g in GETAL.findall(str(tekst))}


def waarnemingen(transcript):
    return "\n".join(r for r in transcript.splitlines() if r.startswith("Observation:"))


def verifieer_punt(punt, transcript):
    """(True, '') als elk getal uit 'staat' en 'moet' in een waarneming voorkomt; anders (False, reden)."""
    bekend = getallen(waarnemingen(transcript))
    for veld in ("staat", "moet"):
        for g in getallen(punt.get(veld, "")):
            if not any(abs(g - b) <= 0.05 for b in bekend):
                return False, f"{veld}: {g} komt in geen enkele tooluitkomst of TCD-tekst voor"
    return True, ""


def verifieer(oordeel, transcript):
    """Geeft (schoon oordeel, afgewezen punten). Een criterium zonder overgebleven punten wordt 'voldoet'."""
    schoon, afgewezen = [], []
    for o in oordeel.get("oordelen", []):
        houden = []
        for p in o.get("punten", []):
            ok, reden = verifieer_punt(p, transcript)
            (houden if ok else afgewezen).append(p if ok else {**p, "criterium": o["criterium"], "reden": reden})
        schoon.append({**o, "punten": houden, "oordeel": "voldoet niet" if houden else "voldoet"})
    return {"oordelen": schoon}, afgewezen


def poort(oordeel, beslis=input):
    """De docent beslist. Zonder 'j' gaat er niets naar de student."""
    antwoord = beslis("Concept naar de student sturen? (j/n) ").strip().lower()
    return "goedgekeurd" if antwoord == "j" else "afgewezen"
