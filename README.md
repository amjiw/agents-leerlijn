# Agents-leerlijn: bouw je eigen agent, stap voor stap

Bij elk theoriehoofdstuk van de cursus bouw je een kleine uitbreiding aan een werkende agent. Je kiest één van twee
routes. Ze volgen dezelfde hoofdstukken en gebruiken dezelfde basis (`gedeeld/`: de lus, de modelkeuze, het nepmodel),
dus je kunt halverwege wisselen.

| Route | Map | De agent | Nodig |
|---|---|---|---|
| **Beoordelen** | `stap_0` … `stap_10` (deze map) | geeft feedback op de berekeningen in een TCD van een student | alleen Python |
| **Ontwerpen** | `ontwerpen/stap_0` … | ontwerpt een aandrijfas, maakt het 3D-model en de werktekening en vult zelf het TCD | alleen Python; CadQuery optioneel |

De route Ontwerpen staat beschreven in `ontwerpen/README.md`. Hieronder staat de route Beoordelen.

## Route Beoordelen

Het onderwerp is steeds hetzelfde: **feedback op de berekeningen in een technisch constructiedossier (TCD)**. Je werkt
met een fictief voorbeeld-TCD van een ophangoog voor een hijsbalk (`materiaal/tcd_ophangoog.md`), waarin bewust twee
fouten zitten. Aan het eind van stap 3 vindt jouw agent ze allebei, met getallen die uit jouw eigen code komen.

| Stap | Hoofdstuk | Je agent kan daarna |
|---|---|---|
| 0 | Opstart | een vraag stellen aan een taalmodel |
| 1 | 1 Wat is een agent | in een lus een tool gebruiken en zelf niets verzinnen |
| 2 | 2 Modellen | op elk model draaien; je meet welk model het best past |
| 3 | 3 Tools en MCP | het hele TCD narekenen met vier tools, die ook als MCP-server werken |
| 4 | 4 Context en kennis | beoordelen met de rubric uit een kennisbank, met bewijs per punt (JSON) |
| 5 | 5 Geheugen | per student onthouden wat hij zei, en zien wat is opgevolgd |
| 6 | 6 Orkestratie | verzonnen punten schrappen (verificateur); de docent beslist (poort) |
| 7 | 7 Skills en harnas | zijn werkwijze als Skill aanbieden; een hook bewaakt het formaat; elk harnasonderdeel is meetbaar |
| 8 | 8 Evalueren | gemeten worden op acht TCD's: overeenstemming, gemiste fouten, vals alarm |
| 9 | 9 Veiligheid | verstopte instructies negeren, geen persoonsgegevens zien, niets zelf versturen |
| 10 | 10 Naar de praktijk | een map met TCD's verwerken naar een wachtrij voor de docent, met kostenraming |

Vanaf stap 4 staan de lus en de gereedschapskist uit stap 1–3 in `gedeeld/`; elke stap voegt één laag toe.

Elke stap duurt 1 tot 2 uur en heeft dezelfde opbouw:

- `README.md`: wat je agent straks kan, de theorie in het kort (met de regel in de code waar je die ziet), de bouwstap, valkuilen;
- `mijn_....py`: startcode met genummerde TODO's;
- `controleer.py`: zegt per onderdeel OK of FOUT, met een tip. Pas als alles OK is, ga je door;
- `uitwerking/`: de volledige uitwerking. Loop je vast, of is je eigen versie stuk? Kopieer de uitwerking en ga verder.

## Twee manieren van bouwen

- **Werkwijze A, zelf typen.** Je vult de TODO's zelf in. Het meest leerzaam als je wilt leren programmeren.
- **Werkwijze B, bouwen met een coding-agent** (bijvoorbeeld Claude Code). Je laat de agent één TODO tegelijk invullen,
  leest wat hij schreef en legt het in je eigen woorden uit, en draait `controleer.py`. Dat is geen valsspelen:
  zo werken ontwikkelaars nu, en in hoofdstuk 7 leer je dit agentisch werken bewust in te richten. De regel is
  wel: je gaat pas door als je elke regel kunt uitleggen.

## Gratis beginnen: het nepmodel

Alles draait standaard op een **nepmodel**: gewone code die zich gedraagt als een taalmodel. Gratis, offline en
altijd hetzelfde antwoord, zodat je je eigen code kunt testen. Een echt model kies je met één instelling:

```
python mijn_agent.py --model claudecode                         Claude via je abonnement (Claude Code geïnstalleerd en ingelogd)
python mijn_agent.py --model anthropic:claude-opus-5-5          Claude via de API (ANTHROPIC_API_KEY; kost tegoed)
python mijn_agent.py --model openai:llama3.2@http://127.0.0.1:11434/v1
                                                                lokaal model via Ollama, of de AI-dienst van je hogeschool
```

Gebruik voor echte TCD's van studenten alleen een model en een omgeving die je hogeschool daarvoor goedkeurt
(zie hoofdstuk 9). Het voorbeeld-TCD is fictief, daarmee kun je vrij oefenen.

## Downloaden

Download de map als zip: https://github.com/amjiw/agents-leerlijn/releases/latest/download/agents-leerlijn.zip
(of bekijk de bestanden op https://github.com/amjiw/agents-leerlijn). Pak de zip uit op een plek die je terugvindt.

## Begin hier

Route Beoordelen: open een terminal in deze map en volg `stap_0/README.md`. Route Ontwerpen: volg
`ontwerpen/stap_0/README.md`. Wie alles wil nalopen: `python test_alles.py` draait
de controles van alle uitwerkingen (en laat zien dat de startbestanden nog TODO's hebben).
