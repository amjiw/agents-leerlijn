# Stap O0 – Installeren en de as live zien

**Na deze stap** draait op je eigen laptop een pagina waarop je de aandrijfas van een rollenbaan aanpast met
schuifjes. Het 3D-model, de werktekening en de controle op de eisen veranderen direct mee. Er zit nog geen AI in.
Je ziet eerst wat de tools doen. In de volgende stappen gaat een agent ze gebruiken. Duur: een half uur.

## De opdracht (fictief, voor lesgebruik)

Een motorreductor drijft via een flexibele koppeling de aandrijfas van een rollenbaan aan. Een kettingwiel op de as
drijft de rollen aan. De as ligt in twee staande lagerhuizen. De gegevens staan in `ontwerpen/kern/opdracht.json`:
1,1 kW bij 40 omw/min, kettingwiel Ø150 mm, lagerafstand 275 mm, materiaal C45. Alle stappen gebruiken dit bestand.

## Installeren

1. Python 3.12 van python.org. Vink bij de installatie **Add python.exe to PATH** aan.
2. Pak `agents-leerlijn.zip` uit en open een terminal in de map `ontwerpen/stap_0`.
   Windows: open de map in de Verkenner, typ `cmd` in de adresbalk en druk op Enter.
3. Controleer: `python controleer_omgeving.py`

Er zijn geen extra pakketten nodig. Het 3D-model, de tekening en de berekeningen zijn gewone Python.
Optioneel, voor later:

| Pakket | Waarvoor | Installeren |
|---|---|---|
| `mcp` | stap O3: je tools in Claude Desktop of Claude Code | `pip install mcp` |
| `cadquery` | een echt CAD-bestand (STEP) voor SolidWorks, FreeCAD of Inventor | `pip install cadquery` |

CadQuery is groot. Het laden kan op een laptop de eerste keer **minuten** duren. Op onze testlaptop duurde het
meer dan 9 minuten. Wil je geen STEP-bestand, sla het dan over: alle stappen werken zonder.

## Starten

```
python live_as.py
```

Je browser opent `http://127.0.0.1:8030`. De pagina draait alleen op je eigen computer en stuurt niets naar buiten.
Stoppen doe je met Ctrl+C in de terminal.

## Probeer dit

1. **Maak het tussenstuk korter.** Eis E1 (lagerafstand 275 mm) wordt rood. Een as moet passen in de machine.
2. **Maak het tussenstuk Ø20.** Het segment kleurt rood, want het is dunner dan d<sub>min</sub> = 23,4 mm uit de
   sterkteberekening. Die berekening laat je in stap O1 door een agent doen.
3. **Maak de kettingwielzitting korter dan 38 mm.** Je krijgt een foutmelding: de spiebaan past er niet meer in.
   Het programma bewaakt de geometrie, ook als straks een agent de maten kiest.
4. **Maak het tussenstuk Ø31.** E6 wordt rood: de schouder voor lager B is nog maar 0,5 mm. Kijk ook bij
   "Afrondingen in de overgangen": de afronding wordt kleiner (R0,2). Die lijst
   leest de tekening zelf en controleert of elke overgang een afronding heeft en of die bemaat is.
5. **Zet alles terug en klik op Opslaan in het TCD.** Open het TCD via de link. Hoofdstuk 3 (3D-model en
   werktekening) is gevuld; de rest staat op "nog leeg" met de stap die het gaat vullen.

## Wat zit erachter? (theorie voor straks)

| Wat je ziet | Hoe het werkt | Stap |
|---|---|---|
| 3D-model | de halve contour van de as wordt rond de hartlijn gewenteld, zoals in een CAD-pakket | O3 |
| Werktekening | getekend uit dezelfde parameters; elke maat wordt teruggemeten in het 3D-model (maatcontrole) | O3, O7 |
| Eisen E1–E6 | gewone code toetst het ontwerp aan de opdracht; een model hoeft dat niet te "vinden" | O3 |
| d<sub>min</sub> | statische sterkteberekening | O1 |
| TCD | elke stap schrijft een hoofdstuk in `ontwerpen/mijn_ontwerp/` | alle |

De kern van de ontwerproute: **het taalmodel kiest, de code rekent, tekent en controleert.** Wat je hier met de
hand doet, gaat een agent straks zelf doen, met dezelfde tools en dezelfde controles.

**Klaar?** Ga naar `../stap_1/README.md`.
