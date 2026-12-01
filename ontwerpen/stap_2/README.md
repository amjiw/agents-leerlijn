# Stap O2 – Modellen vergelijken: van omschrijving naar parameters (hoofdstuk 2)

**Na deze stap** weet je welk model een omschrijving van een as foutloos omzet naar een parameterset (JSON), die
het CAD-gedeelte direct kan bouwen. Je meet dat zelf op tien omschrijvingen. Duur: 1 tot 2 uur.

```
Zet deze as om in een parameterset. De segmenten staan hieronder van rechts naar links:
- koppelingstap: 50 mm lang, Ø25, spiebaan 8 × 40, diepte 4
- lagerzitting B: 25 mm lang, Ø30
...
```
wordt
```json
{"segmenten": [{"naam": "lagerzitting A", "lengte_mm": 25, "diameter_mm": 30}, ...],
 "spiebanen": [{"segment": 5, "breedte_mm": 8, "diepte_mm": 4, "lengte_mm": 40}], "afschuining_mm": 1}
```

## Theorie in het kort → in je code

| Uit hoofdstuk 2 | In deze stap |
|---|---|
| Een taalmodel geeft **tekst**; een programma wil **structuur** | `lees_json()` haalt de JSON uit het antwoord (TODO 1) |
| **Gestructureerde uitvoer** met een schema in de prompt | het schema in `agent.py` (SYSTEEM) |
| **Valideren** voordat je iets met de uitvoer doet | `fouten_in()` (TODO 2) |
| **Geldig is niet goed**: een correcte JSON kan de verkeerde as beschrijven | `goed()` vergelijkt met de referentie (TODO 3) |
| Modellen kiezen op **meten**, niet op reputatie: kwaliteit, tokens en tijd | `toets()` en de tabel |

## Bouwen

Open `mijn_vergelijk.py`. Er staan drie TODO's:

1. **`lees_json`.** Haal de JSON uit het antwoord, ook als er tekst of ```json omheen staat.
2. **`fouten_in`.** Gebruik de geometriecontrole van het CAD-gedeelte en voeg één eigen controle toe: elk segment
   heeft een naam.
3. **`goed`.** Vergelijk met de referentie: segmenten in de juiste volgorde, spiebanen op het juiste segment en de
   afschuining.

Controleer met `python controleer.py`. Draai daarna de vergelijking:

```
python mijn_vergelijk.py
```

```
model                             geldig   goed   tokens    sec  fout bij
nep                                 100%   100%     2415    0.0  -
nep-gokker                           20%    10%     2415    0.0  rb1, rb1_omgekeerd, twee_spiebanen, ...
```

De nep-gokker maakt twee fouten die echte modellen ook maken. Hij telt de segmenten vanaf 1 in plaats van 0, en hij
negeert "van rechts naar links". De eerste fout vangt `fouten_in` soms: dan past de spiebaan niet. De tweede levert
een geldige maar verkeerde as op. Alleen `goed` ziet dat.

## Probeer het met een echt model

```
python mijn_vergelijk.py --modellen nep claudecode
python mijn_vergelijk.py --modellen anthropic:claude-opus-5-5 anthropic:claude-haiku-5-5 --runs 3
```

Met `--runs 3` krijgt elk model elke vraag drie keer. Zo zie je ook of een model **stabiel** is.

## Valkuilen

- **Alleen `json.loads` proberen.** Modellen zetten er graag een vriendelijke zin omheen.
- **De fout bij het model leggen terwijl je prompt onduidelijk is.** Lees de vragen waarop het misgaat. Staat er
  echt wat het model had moeten doen?
- **Vergeten dat het model niets mag uitrekenen.** De prompt zegt "neem getallen letterlijk over". Wil je een
  lagerafstand of een totale lengte, laat die dan door code uitrekenen (in stap O3 doet `controleer_eisen` dat).

## Voor het onderwijs

Laat studenten een omschrijving schrijven die het beste model toch verkeerd begrijpt. Dat is een goede oefening in
eenduidig specificeren, en dat is ook in een TCD belangrijk.

**Klaar?** Ga naar `../stap_3/README.md`.
