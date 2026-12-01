# Spoor Ontwerpen: een agent die ontwerpt, tekent en het TCD vult

In dit spoor bouw je een agent die **de aandrijfas van een rollenbaan** ontwerpt. Hij rekent de as door, maakt het
3D-model en de werktekening, controleert alles met code en schrijft het TCD. Bij elk theoriehoofdstuk leert de agent
één ding bij, en na elke stap is het TCD een hoofdstuk verder (`ontwerpen/mijn_ontwerp/tcd.html`).

De kern: **het taalmodel kiest, de code rekent, tekent en controleert.**

| Stap | Hoofdstuk | De agent kan daarna | TCD | Status |
|---|---|---|---|---|
| O0 | Opstart | (nog geen AI) de as live aanpassen in je browser: 3D-model, tekening en eisen veranderen mee | 3 | klaar |
| O1 | 1 Wat is een agent | de minimale asdiameter bepalen met een rekentool, in een lus, zonder iets te verzinnen | 1, 2 | klaar |
| O2 | 2 Modellen | een omschrijving omzetten in een parameterset (JSON); je meet welk model dat foutloos doet | – | klaar |
| O3 | 3 Tools en MCP | de as zelf ontwerpen, de eisen toetsen en de as verbeteren, de spanning controleren en de tekening maken; ook als MCP-server | 1–3 | klaar |
| O4 | 4 Kennis | lager, materiaal en spie kiezen uit een catalogus en een normtabel, met bronvermelding | 4 | klaar |
| O5 | 5 Geheugen | revisies A → B → C bijhouden en de volgende dag verder werken | 5 | klaar |
| O6 | 6 Orkestratie | een belastinggeval kiezen; FEM als tweede agent die de handberekening controleert | 6 | klaar |
| O7 | 7 Skills en harnas | tekenregels als Skill; een hook houdt een foute tekening tegen | 7 | klaar |
| O8 | 8 Evalueren | massa minimaliseren binnen de eisen, gemeten op 8 opdrachten met een bekend optimum | 8 | klaar |
| O9 | 9 Veiligheid | alleen parameters, nooit zelfgeschreven code uitvoeren; vrijgave alleen door een mens | 9 | klaar |
| O10 | 10 Praktijk | één opdracht wordt een volledig TCD; unieke opdrachten per student met uitwerking | alle | klaar |

De opbouw per stap is gelijk aan die in het spoor Beoordelen: een `README.md` met theorie gekoppeld aan de code,
startcode `mijn_....py` met TODO's, `controleer.py` en een `uitwerking/`. De lus, de modelkeuze en het nepmodel komen
uit `../gedeeld/`; wat bij het ontwerpen hoort, staat in `kern/`:

| Bestand in `kern/` | Wat het doet |
|---|---|
| `opdracht.json` | de ontwerpopdracht (fictief): belasting, onderdelen op de as, eisen E1–E5 |
| `asmodel.py` | de as als parameters: controle, massa, doorsneden, 3D-net, STL; optioneel STEP met CadQuery |
| `tekening.py` | werktekening (SVG, A3) met maten, doorsneden, titelblok en CONCEPT-stempel; maatcontrole |
| `rekenen.py` | de sterkteberekening (de referentie voor je eigen tool) en de momentenlijn |
| `eisen.py` | toetst een ontwerp aan E1–E5 |
| `tcd.py` | de ontwerpmap en het TCD (HTML met 3D-viewer) |
| `ontwerptools.py`, `agentbasis.py` | de gereedschapskist en de agentlus uit O3, als bouwsteen voor O4 en verder |
| `kennis.py`, `kennis/` | kennisbank: ontwerpregels, lescatalogus lagers, spieën (DIN 6885), componenten (O4) |
| `revisies.py`, `wijzigingen/` | revisies en wijzigingsverzoeken in de ontwerpmap (O5) |
| `balk.py` | balk-FEM en snelle doorbuiging, alleen Python (O6, O8) |
| `tekencontrole.py` | de tekenregels T1–T4 als controle (O7, O10) |
| `ontwerpruimte.py` | keuzes, eisen en het systematische optimum (O8, O10) |

Er zijn **geen extra pakketten** nodig: 3D-model, tekening en berekening zijn gewone Python, de 3D-viewer draait in
je browser. CadQuery (STEP-export) en `mcp` (stap O3) zijn optioneel.

**Begin hier:** `stap_0/README.md`.
