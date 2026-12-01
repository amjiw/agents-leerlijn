# Stap O4 – Kennis: lager, spie en materiaal met bron (hoofdstuk 4)

**Na deze stap** kiest je agent het lager, de spieën en het materiaal van de aandrijfas. De eisen, catalogus- en
normwaarden zoekt hij op in een kennisbank, en elke keuze in het TCD heeft een bron. Hoofdstuk 4 van het TCD is dan
gevuld. Duur: 1 tot 2 uur.

```
Action: {"tool": "zoek_kennis", "args": {"vraag": "levensduur lager rollenbaan uur"}}
Observation: {"passages": [{"kop": "Levensduur van lagers in een rollenbaan", "tekst": "... minstens 50 000 uur ...", "bron": "ontwerpregels.md, § ..."}]}
Action: {"tool": "kies_lager", "args": {"boring_mm": 30, "P_N": 2865, "n_omw_min": 40, "L10h_eis": 50000}}
Observation: {"lager": "6206", "L10h": 148219, "getoetst": [{"type": "6006", "L10h": 46564}, ...], "bron": "Lescatalogus ..."}
```

## Theorie in het kort → in je code

| Uit hoofdstuk 4 | In deze stap |
|---|---|
| **Context** bepaalt wat een model kan: wat niet in de context staat, gokt het | de nep-gokker neemt 20 000 h aan en kiest het te lichte lager 6006 |
| **Ophalen (retrieval)**: zoek de passage, geef die mee | `zoek_kennis` in `mijn_kennis.py` (passages met kop en bron) |
| **Gestructureerde kennis** in een tool, niet in de prompt | `kies_lager` en `kies_spie` lezen de catalogus en de normtabel (TODO 1 en 2) |
| **Bronvermelding** maakt een antwoord controleerbaar | elke uitkomst heeft `bron`; het TCD toont hem per keuze |
| Controleer of een eis echt uit de bron komt | `eis_uit_kennis()` in `agent.py` markeert een gegokte eis |

De kennisbank staat in `ontwerpen/kern/kennis/`: `ontwerpregels.md` (passages), `lagers.json` (lescatalogus
groefkogellagers), `spieen.json` (DIN 6885) en `componenten.json`. Pas ze aan voor je eigen vak; de agent verandert niet.

## Bouwen

1. **`kies_lager`.** Reken voor elk lager met de juiste boring L10h = (C / P)³ · 10⁶ / (60 · n), en kies het lichtste
   lager dat de eis haalt.
2. **`kies_spie`.** Zoek in de normtabel de regel waarvoor d_van < d ≤ d_tot. Let op de grens: bij precies 30 mm
   hoort 8 × 7.

```
python controleer.py
python agent.py                        hoofdstuk 4 in het TCD
python agent.py --model nep-gokker     zonder kennisbank: welk lager en wat zegt het TCD?
python agent.py --model claudecode
```

## Wat valt op?

- **6006 of 6206?** Met de gegokte eis van 20 000 h lijkt het lichte lager 6006 prima (46 564 h). De echte eis voor
  een rollenbaan in continubedrijf is 50 000 h, en dan is 6206 nodig. Het model "wist" geen verkeerd feit: het miste
  een feit. Dat is het meest voorkomende probleem met context.
- **Een echt model doet het goed als de kennis te vinden is.** Claude zocht in onze proef de eis op, koos 6206 en
  noemde bij elke keuze de bron (9 aanroepen, ongeveer een minuut).
- **De spieën uit de opdracht kloppen met de norm.** Het TCD zegt het erbij. Wijkt een spie af, dan zie je dat ook.

## Valkuilen

- **C in kN en P in N.** Reken C om naar newton, anders wordt L10h een factor 10⁹ te klein.
- **De grens van de tabel.** "Boven 22 tot en met 30" is `22 < d <= 30`.
- **Te veel in de prompt.** Zet de hele catalogus niet in de systeemprompt. Een tool die opzoekt, is controleerbaar
  en blijft klein.

**Klaar?** Ga naar `../stap_5/README.md`.
