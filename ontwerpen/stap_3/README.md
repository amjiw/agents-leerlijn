# Stap O3 – Tools en MCP: de agent ontwerpt en tekent de as (hoofdstuk 3)

**Na deze stap** ontwerpt je agent de aandrijfas zelf. Hij leest de opdracht, rekent de minimale diameter uit,
bouwt de as, toetst de eisen en past de as aan tot alles klopt. Daarna controleert hij de spanning en maakt hij de
werktekening. Het TCD heeft dan hoofdstuk 1 tot en met 3. Met dezelfde tools als MCP-server kun je ook in Claude
Desktop of Claude Code vragen: *"ontwerp de as en laat de tekening zien"*. Duur: 2 uur.

```
Action: {"tool": "lees_opdracht", "args": {}}
Action: {"tool": "minimale_asdiameter", "args": {"P_kW": 1.1, ...}}         -> d_min = 23,4 mm
Action: {"tool": "maak_as", "args": {"segmenten": [...], "spiebanen": [...]}} -> 350 mm, 2,12 kg
Action: {"tool": "controleer_eisen", "args": {}}                            -> E1..E5 voldoen
Action: {"tool": "doorsnede", "args": {"x_mm": 62.5}}                       -> von Mises 71,0 MPa (toelaatbaar 215)
Action: {"tool": "maak_tekening", "args": {}}                               -> 13 maten teruggemeten, akkoord
Final Answer: ontwerp klaar ...
```

## Theorie in het kort → in je code

| Uit hoofdstuk 3 | In deze stap |
|---|---|
| Een **tool** = naam + beschrijving + parameters; de beschrijving is de handleiding voor het model | de docstrings in `mijn_tools.py`; `agent.py` bouwt er de toollijst van |
| Tools met **toestand**: het ontwerp blijft bewaard tussen aanroepen | `STAAT` in `mijn_tools.py` |
| **Foutmeldingen** zijn waarnemingen waar het model van leert | `{"fout": "spiebaan past niet in segment 2 ..."}` |
| **Terugkoppeling**: de agent toetst en verbetert | `controleer_eisen`; probeer `--model nep-slordig` |
| **MCP**: dezelfde tools voor elke client, zonder ze opnieuw te schrijven | `mcp_server.py` |
| **Verificatie** in de tool, niet in de prompt | `maak_tekening` meet elke maat terug in het 3D-model |

## Bouwen

Open `mijn_tools.py`. De meeste tools zijn klaar; er staan twee TODO's:

1. **`doorsnede`.** Reken de buigspanning, de wringspanning en de von Mises-spanning uit, en vergelijk met de
   toelaatbare spanning (R<sub>e</sub> / S). Het weerstandsmoment met spiebaan krijg je van het CAD-gedeelte.
2. **`maak_tekening`.** Laat de tekening en het 3D-model maken en keur de tekening af als een maat niet terug te meten is.

Controleer met `python controleer.py`. Draai daarna de agent:

```
python agent.py                      nepmodel
python agent.py --model nep-slordig  eerst een fout ontwerp; de agent leest de eisencontrole en verbetert het
python agent.py --model claudecode   een echt model ontwerpt de as
```

Open `ontwerpen/mijn_ontwerp/tcd.html`. Hoofdstuk 2 en 3 hebben het label *concept, gemaakt met een AI-agent*.

## De MCP-server in Claude Code of Claude Desktop

```
claude mcp add as-ontwerp -- python mcp_server.py        (vanuit deze map)
```

Vraag dan bijvoorbeeld:

- *"Lees de opdracht en ontwerp de as. Laat zien welke eisen voldoen."*
- *"Waar in de as is de von Mises-spanning het hoogst? Controleer elke 10 mm."*
- *"Maak het tussenstuk zo licht mogelijk binnen de eisen en maak daarna de tekening."*

Voor de Claude-desktopapp zet je dezelfde opdracht in het configuratiebestand van de app (Instellingen →
Ontwikkelaar → Config bewerken): `"as-ontwerp": {"command": "python", "args": ["<volledig pad>/mcp_server.py"]}`.

## Wat valt op?

- **De zwaarst belaste doorsnede ligt niet waar je denkt.** Onder het kettingwiel is het moment het grootst, maar de
  as is daar Ø35. In het tussenstuk (Ø32, x = 200 mm) is de von Mises-spanning met 72,8 MPa hoger, door het koppel.
  Een agent die alleen d<sub>min</sub> toetst, mist dat. Laat hem de doorsnede op meerdere plaatsen controleren.
- **Het model kiest, de code beslist.** De agent kiest de diameters. Of de as voldoet, bepalen `controleer_eisen`
  en `doorsnede`, en niet de zelfverzekerde toon van het eindantwoord.
- **De tekening is gecontroleerd.** Elke diameter en lengte op de tekening is teruggemeten in het 3D-model. Een
  tekening die niet bij het model past, kan de agent niet opleveren.

## Valkuilen

- **Factor 1000.** De momenten zijn in N·m en de weerstandsmomenten in mm³.
- **Vage docstrings.** Het model ziet alleen de docstring. Staat er niet in dat `segment` bij 0 begint, dan gokt het.
- **Het TCD uit het eindantwoord vullen.** `schrijf_tcd` gebruikt de STAAT van de tools, dus het gebouwde en
  gecontroleerde ontwerp.

## Verdieping (keuze)

- Optioneel: STEP-export voor je CAD-pakket. Met CadQuery geïnstalleerd geeft `asmodel.step(STAAT["as"], "as.step")`
  een echt CAD-model, met de spiebanen gefreesd. De eerste import kan minuten duren.
- Uitwerking 3.V2 in de cursus gaat verder: vermoeiing, een FEM-model van de spiebaan en een samenbouw.

**Klaar?** Je agent ontwerpt, rekent, tekent en documenteert. De volgende stappen (O4–O10) breiden hem uit met
kennis (lager- en materiaalkeuze), geheugen (revisies), FEM, optimalisatie en vrijgave.
