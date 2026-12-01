# Stap 8 – Evalueren: werkt mijn agent? (hoofdstuk 8)

**Na deze stap** weet je hoe goed je agent is. Je meet op acht fictieve TCD's met een bekend juist oordeel, en je
vergelijkt het harnas met een kale agent. Duur: 2 uur.

```
opstelling                         overeenst.  gemist  vals al.  tools  concept?
agent met harnas                         100%       0         0   11.0  ja
kale agent (geen tools)                   66%      11         0    0.0  nee
verzinner zonder verificateur             81%       0         6   11.0  nee
verzinner met verificateur               100%       0         0   11.0  ja

kale agent (geen tools): gemist R4 (5x), gemist R1 (3x), gemist R2 (2x), gemist R3 (1x)
```

## Theorie in het kort → in je code

| Uit hoofdstuk 8 | In stap 8 |
|---|---|
| **Evaluatieset** met een bekend juist antwoord | `materiaal/evalset/` + `verwacht.json` (uitgerekend met formules, los van de agent) |
| **Faalwijzen** tellen in plaats van één cijfer | `vergelijk()` en de Counter in `samenvatting()` |
| **Gemist en vals alarm** wegen niet even zwaar | een gemiste fout bereikt de student niet; daarom drempel: 0 gemist |
| **Traject meten**, niet alleen het eindantwoord | kolom *tools*, en het kortste pad over geslaagde runs |
| **Kaal tegenover harnas** | de vier opstellingen |
| **Drempel** voor inzet | `mag_concept_schrijven()`: overeenstemming ≥ 95 % en niets gemist |

## Bouwen

Open `mijn_evaluatie.py`. Er staan twee TODO's:

1. **`vergelijk`**: per criterium goed, gemist of vals alarm.
2. **De faalwijzen tellen**: hoe vaak "gemist R1", "vals alarm R2", enzovoort.

```
python evalueer.py
python controleer.py
python evalueer.py --model claudecode      jouw agent met een echt model (12 aanroepen per TCD)
```

## Opdracht

1. Draai de evaluatie met een echt model. Waar wijkt het af? Lees het transcript van één afwijking en benoem de
   faalwijze. Vergelijk met de faalwijzen die je in hoofdstuk 1 verwachtte.
2. Maak een negende TCD met een fout die nog niet in de set zit (zie `materiaal/maak_tcd.py`). Vindt je agent hem?
3. Voor je eigen onderwijs: verzamel twintig geanonimiseerde beoordelingen van docenten en meet de overeenstemming.
   Pas daarna beslis je of de agent een eerste concept mag schrijven.

## Valkuilen

- **Eén run zegt weinig** met een echt model. Draai de set een paar keer.
- **Het juiste antwoord uit dezelfde tools halen** als de agent gebruikt: dan meet je niets. `maak_tcd.py` rekent
  zelf.
- **Een LLM als beoordelaar** (LLM-judge) is handig voor tekstkwaliteit, maar valideer hem eerst op gevallen
  waarvan je het juiste oordeel kent. Objectieve dingen controleer je met code.

**Klaar?** Ga naar `stap_9/README.md`.
