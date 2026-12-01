"""praktijk.py - stap 10 (uitwerking): wat het kost, en of de agent beter wordt.

- kosten: tokens x prijs per miljoen tokens (prijzen.json; vul de actuele prijzen zelf in);
- raming: van één gemeten TCD naar een cohort (studenten x versies);
- verbeterlus: elke correctie van de docent wordt bewaard, en per maand volg je de overeenstemming.
"""
import collections


def kosten(tokens_in, tokens_uit, prijs):
    """Kosten in euro, of None als de prijs onbekend is. prijs = {"in": euro per M tokens, "uit": euro per M tokens}."""
    if prijs is None:
        return None
    return round(tokens_in / 1e6 * prijs["in"] + tokens_uit / 1e6 * prijs["uit"], 4)


def raming(per_tcd_in, per_tcd_uit, studenten, versies, prijs):
    """Tokens en kosten voor een cohort: elke student levert 'versies' keer een TCD in."""
    n = studenten * versies
    return {"tcds": n, "tokens_in": per_tcd_in * n, "tokens_uit": per_tcd_uit * n,
            "euro": kosten(per_tcd_in * n, per_tcd_uit * n, prijs)}


def overeenstemming_per_maand(correcties):
    """{'2026-09': 0.5, ...}: per maand het deel van de oordelen waarin agent en docent het eens waren."""
    per = collections.defaultdict(list)
    for c in correcties:
        per[c["datum"][:7]].append(c["agent"] == c["docent"])
    return {m: round(sum(v) / len(v), 2) for m, v in sorted(per.items())}
