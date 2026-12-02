# Stap O5 – Geheugen: de volgende dag verder, met revisies (hoofdstuk 5)

**Na deze stap** werkt je agent verder aan een bestaand ontwerp. Hij leest wat er al is, verwerkt een
wijzigingsverzoek van de klant (1,5 kW, een koppeling met boring 28 mm) en past de as aan. Daarna legt hij het
resultaat vast als revisie B, naast revisie A, die nooit wordt overschreven. Het TCD krijgt hoofdstuk 5 (revisies) en
een bijgewerkte berekening. Duur: 1 tot 2 uur.

```
Action: {"tool": "lees_geheugen", "args": {}}
Observation: {"revisies": [{"revisie": "A", ...}], "open_wijzigingen": ["WV-01"], "laatste": {...}}
Action: {"tool": "lees_wijzigingsverzoek", "args": {"wid": "WV-01"}}
Action: {"tool": "pas_opdracht_aan", "args": {"wid": "WV-01"}}
Action: {"tool": "minimale_asdiameter", ...}       -> d_min = 25,9 mm (was 23,4)
Action: {"tool": "maak_as", ...}  -> {"tool": "controleer_eisen"}  -> {"tool": "leg_revisie_vast", "args": {"reden": "WV-01: ..."}}
Final Answer: WV-01 verwerkt in revisie B: koppelingstap: Ø25 → Ø28.
```

## Theorie in het kort → in je code

| Uit hoofdstuk 5 | In deze stap |
|---|---|
| Een taalmodel onthoudt niets tussen gesprekken; geheugen is iets wat je **bouwt** | de ontwerpmap: `revisies/A.json`, `B.json`, `opdracht_actueel.json` |
| **De map als geheugen**: leesbaar, controleerbaar, te versiebeheren | `lees_geheugen` geeft revisies en open wijzigingsverzoeken |
| Bewaar **feiten met herkomst**, geen samenvattingen van het model | elke revisie bewaart ontwerp, berekening (uit de tool) en reden |
| **Nooit overschrijven**; wijzigingen zijn traceerbaar | `nieuwe_revisie` (TODO 2) weigert een bestaande letter |
| Wat is er veranderd? Laat **code** het verschil bepalen | `verschil` (TODO 1) |

## Bouwen

1. **`verschil(oud, nieuw)`.** Vergelijk twee ontwerpen per segmentnaam: diameter, lengte en spiebanen.
2. **`nieuwe_revisie(p, reden)`.** Volgende letter, datum, reden, verschil met de vorige revisie, en nooit overschrijven.

```
python controleer.py
python agent.py                  verwerkt WV-01 (het ontwerp uit O3 wordt eerst revisie A)
python agent.py                  nog een keer: de agent ziet in zijn geheugen dat er niets meer open staat
python agent.py --opnieuw        opnieuw oefenen (wist revisies en de actuele opdracht)
```

**Let op:** na deze stap rekent de hele route met de actuele opdracht (1,5 kW). Dat hoort zo: het ontwerp is
gewijzigd. Met `--opnieuw` ga je terug naar de oorspronkelijke opdracht.

## Wat valt op?

- **De agent verandert alleen wat nodig is.** De koppelingstap wordt Ø28; het tussenstuk (Ø34) is nog steeds dik genoeg
  voor d<sub>min</sub> = 25,9 mm. Revisie B noemt precies één wijziging.
- **De tweede keer gebeurt er niets.** Het geheugen zegt dat WV-01 verwerkt is. Een agent zonder geheugen zou het
  verzoek opnieuw uitvoeren, of erger, een nieuwe revisie maken van hetzelfde.

## Valkuilen

- **Het geheugen laten schrijven door het model** ("vat samen wat je deed"). Dan bewaar je ook zijn vergissingen.
  Hier schrijft de code wat de tools opleverden.
- **Revisie overschrijven** omdat het "maar een kleine wijziging" is. Een TCD moet laten zien wat er wanneer en
  waarom veranderde.

**Klaar?** Ga naar `../stap_6/README.md`.
