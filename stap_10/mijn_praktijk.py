"""mijn_praktijk.py - stap 10: wat het kost, en of de agent beter wordt. Vul TODO 1 tot en met 3 in; draai daarna
python controleer.py

- kosten: tokens x prijs per miljoen tokens (prijzen.json; vul de actuele prijzen zelf in);
- raming: van één gemeten TCD naar een cohort (studenten x versies);
- verbeterlus: elke correctie van de docent wordt bewaard, en per maand volg je de overeenstemming.
"""
import collections


def kosten(tokens_in, tokens_uit, prijs):
    """Kosten in euro, of None als de prijs onbekend is. prijs = {"in": euro per M tokens, "uit": euro per M tokens}."""
    if prijs is None:
        return None
    # TODO 1: tokens_in / 1 miljoen x prijs["in"] + tokens_uit / 1 miljoen x prijs["uit"], afgerond op 4 decimalen.
    return 0.0


def raming(per_tcd_in, per_tcd_uit, studenten, versies, prijs):
    """Tokens en kosten voor een cohort: elke student levert 'versies' keer een TCD in."""
    # TODO 2: n = studenten x versies; geef {"tcds": n, "tokens_in": ..., "tokens_uit": ..., "euro": kosten(...)} terug.
    return {"tcds": 0, "tokens_in": 0, "tokens_uit": 0, "euro": None}


def overeenstemming_per_maand(correcties):
    """{'2026-09': 0.5, ...}: per maand het deel van de oordelen waarin agent en docent het eens waren."""
    per = collections.defaultdict(list)
    # TODO 3: groepeer op maand (de eerste 7 tekens van c["datum"]) of agent en docent het eens waren
    #         (c["agent"] == c["docent"]), en geef per maand het aandeel 'eens' terug, afgerond op 2 decimalen.
    return {m: round(sum(v) / len(v), 2) for m, v in sorted(per.items())}
