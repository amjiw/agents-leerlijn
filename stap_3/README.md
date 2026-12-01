# Stap 3 – Een gereedschapskist en MCP: het hele TCD narekenen (hoofdstuk 3)

**Na deze stap** leest je agent het voorbeeld-TCD zelf, rekent elk getal na met vier tools en geeft genummerde
feedback. Dezelfde tools kan ook Claude Code of een andere MCP-client gebruiken. Duur: 2 uur.

```
=== Feedback (concept) ===
1. Sectie 3: de trekspanning is 88,4 MPa, niet 69,4 MPa. Het TCD rekent met A = d^2; ...
2. Sectie 4: de vloeigrens van S235JR is 235 MPa, niet 355 MPa (dat is S355). Toelaatbaar is dan 156,7 MPa.
3. Sectie 5: de schuifspanning in de pen (63,7 MPa) klopt.
4. Conclusie: de stang voldoet nog steeds (88,4 <= 156,7 MPa, benutting 0,56), maar met minder marge ...
```

## Theorie in het kort → in je code

| Uit hoofdstuk 3 | In stap 3 |
|---|---|
| Een **tool** is een functie met een naam, parameters en een beschrijving | de functies in `mijn_tools.py` |
| De **beschrijving is de interface** voor het model: het ziet alleen die tekst | `toollijst()` in `agent.py` bouwt hem uit de docstrings |
| **Getallen komen uit tools**, ook materiaalwaarden, nooit uit het geheugen van het model | `materiaal()` leest de tabel |
| **Foutmeldingen voor het model**: zeg wat wel kan, zodat het zich herstelt | `{"fout": "onbekend materiaal ... Bekend: ..."}` |
| **MCP**: één standaard om tools aan te bieden aan elke client | `mcp_server.py` meldt dezelfde functies aan |
| **Kennis ophalen** in plaats van alles in de prompt zetten | `lees_tcd(sectie)`: de agent leest alleen wat hij nodig heeft |

## Bouwen

`agent.py` is je agent uit stap 1 en 2 met twee veranderingen: de tools komen uit `mijn_tools.py`, en de
systeemprompt zet de toollijst automatisch in elkaar. Kijk wat het model te zien krijgt:

```
python agent.py --uitwerking
```

Open `mijn_tools.py`. `trekspanning` en `lees_tcd` zijn al klaar. Er staan twee TODO's:

1. **`afschuiving_pen`**: τ = F / (sneden · π·d²/4), voor een enkel- of dubbelsnedige pen.
2. **`materiaal`**: zoek het materiaal op in `materiaal/materialen.json`. Bij een onbekende naam noem je in de
   foutmelding welke namen wel bestaan.

```
python agent.py
python controleer.py
```

De controle start ook je MCP-server en vraagt de tools op, zoals een MCP-client dat doet.

## Je tools in Claude Code (MCP)

Vanuit de map `stap_3`:

```
claude mcp add tcd-tools -- python mcp_server.py
claude
```

Vraag dan: *"Lees sectie 4 van het TCD en controleer de vloeigrens met de materiaaltool."* Claude Code gebruikt nu
jouw tools. In `mcp_server.log` zie je elke aanroep. Er staat geen rekenwerk in `mcp_server.py`: de server meldt
alleen de functies aan. Eén gereedschapskist, twee gebruikers: je eigen agent en elke MCP-client.

## Opdracht: je eigen tool

Draai de agent met een echt model (`python agent.py --model claudecode`). Een goed model meldt eerlijk wat het
**niet** kon narekenen, bijvoorbeeld: *"Ik heb geen rekentool voor de toelaatbare spanning; die heb ik niet
nagerekend."* Precies zo hoort het. Los het op:

1. Voeg aan `mijn_tools.py` een tool `toelaatbare_spanning(Re_MPa, veiligheid, soort="trek")` toe, met een
   heldere docstring (bij afschuiving: 0,58 · Re / veiligheid).
2. Voeg hem toe aan `TOOLS`. Je hoeft agent.py en mcp_server.py niet aan te passen. Waarom niet?
3. Draai de agent opnieuw. Rekent hij nu alles na?

## Valkuilen

- **Een vage docstring** ("rekent iets met een pen") geeft verkeerde argumenten. Schrijf eenheden in de
  parameternamen (`F_N`, `d_mm`) en zeg wat de tool teruggeeft.
- **Een foutmelding zonder uitweg** ("fout") laat het model gokken. Zeg wat wel kan.
- **Print nooit iets naar het scherm in de MCP-server**: stdout is het kanaal tussen client en server. Log naar
  een bestand.
- **De materiaaltabel is indicatief.** Voor echt werk: de norm of het materiaalcertificaat. Dat hoort in de
  `bron` die de tool meegeeft, zodat de agent het kan noemen.

## Verdieping (keuze)

- Uitwerking 3.V: een MCP-server voor as-lagering (rekenkern met controles).
- Uitwerking 3.V2 en 3.V3: een CAD-server en fabricagetekeningen (vergt CadQuery of FreeCAD; ★★★).

**Volgende stap (hoofdstuk 4):** de agent krijgt de rubric en de eisen als context, zodat hij niet alleen
narekent maar ook beoordeelt.
