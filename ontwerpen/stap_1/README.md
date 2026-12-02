# Stap O1 – De lus: een agent die een as dimensioneert (hoofdstuk 1)

**Na deze stap** bepaalt je agent de minimale diameter van de aandrijfas. Hij kiest zelf de rekentool, jouw code
rekent, en het resultaat komt als hoofdstuk 1 en 2 in het TCD. Duur: 1 tot 2 uur.

```
Vraag: Bepaal de minimale asdiameter ... P = 1,1 kW, n = 40 omw/min, kettingwiel d = 150 mm ...
Thought: De asdiameter haal ik met de rekentool; ik reken niet zelf.
Action: {"tool": "minimale_asdiameter", "args": {"P_kW": 1.1, "n_omw_min": 40, ...}}
Observation: {"T_Nm": 262.6, "F_N": 3502, "Mb_Nm": 143.2, "Mv_Nm": 268.8, "d_min_mm": 23.4}   <- JOUW code
Final Answer: de minimale asdiameter is 23,4 mm.
```

## Theorie in het kort → in je code

| Uit hoofdstuk 1 | In `mijn_agent.py` |
|---|---|
| Een agent is een **taalmodel in een lus** dat waarneemt, kiest en handelt | de `for`-lus in `agent()` |
| Het model **kiest** een tool en de argumenten | de regel `Action: {...}` die het model schrijft |
| De **code voert uit**; het model rekent niet | `minimale_asdiameter()` (TODO 1) en `TOOLS[...]` (TODO 3) |
| De **waarneming** gaat terug naar het model | `Observation: ...` achter het transcript (TODO 4) |
| **Harnas**: grenzen en stopregels om het model heen | `max_stappen`, het stopwoord (TODO 2), de foutmeldingen |
| Uitkomsten komen uit de tool, niet uit de tekst | `schrijf_tcd()` neemt de getallen uit de tooluitkomst |

## De techniek

De as ligt op twee lagers A en B (afstand L). Het kettingwiel op afstand a van A trekt met de kettingkracht F.
Het koppel T loopt van het kettingwiel naar de koppeling. Een eerste, statische toets:

- T = 9550 · P / n en F = 2 · T / d<sub>kettingwiel</sub>
- R<sub>A</sub> = F · (L − a) / L, en M<sub>b</sub> = R<sub>A</sub> · a (onder het kettingwiel)
- M<sub>v</sub> = √(M<sub>b</sub>² + 0,75 · T²) (von Mises)
- d<sub>min</sub> = ∛(32 · M<sub>v</sub> · S / (π · R<sub>e</sub>))

Kerven en wisselende buiging (vermoeiing) komen in stap O6. Deze maat is een begin, geen eindcontrole.

## Bouwen

Open `mijn_agent.py`. Er staan vier TODO's:

1. **De tool.** Reken R<sub>A</sub>, M<sub>b</sub>, M<sub>v</sub> en d uit. Let op de eenheden: R<sub>e</sub> is in N/mm², dus het moment moet in N·mm.
2. **Het stopwoord.** Laat het model ophouden vóór `Observation:`.
3. **De actie uitvoeren.** Zoek de regel `Action: {...}`, lees de JSON en roep de tool aan.
4. **De waarneming terugzetten.** Voeg `Observation: {...}` toe aan het transcript.

Probeer tussendoor `python mijn_agent.py`. Controleer daarna met `python controleer.py`.

Open daarna `ontwerpen/mijn_ontwerp/tcd.html`. Hoofdstuk 1 en 2 zijn gevuld. Hoofdstuk 3 heb je in O0 zelf opgeslagen
(of het staat nog op "leeg").

**Werkwijze B (met een coding-agent).** Vraag bijvoorbeeld: *"Vul alleen TODO 1 in mijn_agent.py in en leg in drie
zinnen uit waarom het moment maal 1000 moet."* Lees de code, draai `controleer.py`, en ga dan pas naar TODO 2.

## Waarom het stopwoord?

Een taalmodel schrijft gewoon door. Na `Action:` is de meest waarschijnlijke voortzetting een `Observation:` met een
getal dat er geloofwaardig uitziet. De controle test dat met een model dat 2,3 mm verzint. Dat getal is gerekend met
M<sub>v</sub> in N·m in plaats van N·mm, een fout die je in TCD's van studenten ook tegenkomt.

## Probeer het met een echt model

```
python mijn_agent.py --model claudecode
```

Vergelijk ook `--model nep-gokker`: die slaat de tool over. Het TCD blijft dan ongewijzigd, want `schrijf_tcd()` vult
alleen wat uit een tool kwam.

## Valkuilen

- **N·m en N·mm door elkaar.** De diameter wordt dan een factor 10 te klein (∛1000 = 10).
- **`json.loads` faalt** omdat het model tekst om de JSON zet: zoek alleen het stuk tussen `{` en `}`.
- **Het TCD uit de tekst van het model vullen.** Dan kan een verzonnen getal in je dossier belanden.

**Klaar?** Ga naar `../stap_2/README.md`.
