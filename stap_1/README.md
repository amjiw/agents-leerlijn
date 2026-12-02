# Stap 1 – De lus: je eerste agent (hoofdstuk 1)

**Na deze stap** controleert je agent een spanning uit een TCD. Hij kiest zelf een tool, jouw code rekent, en
hij verzint geen getallen. Duur: 1 tot 2 uur.

```
Vraag: ... diameter van 12 mm ... 10 kN; de student rekent 69,4 MPa. Klopt dat?
Thought: De trekspanning haal ik met de tool; ik reken niet zelf.
Action: {"tool": "trekspanning", "args": {"F_N": 10000, "d_mm": 12}}
Observation: {"spanning_MPa": 88.4, "A_mm2": 113.1}          <- door JOUW code geschreven
Final Answer: de spanning is 88,4 MPa.
```

## Theorie in het kort → in je code

| Uit hoofdstuk 1 | In `mijn_agent.py` |
|---|---|
| Een agent is een **taalmodel in een lus** dat waarneemt, kiest en handelt | de `for`-lus in `agent()` |
| Het model **kiest** een tool en de argumenten | de regel `Action: {...}` die het model schrijft |
| De **code voert uit**; het model rekent niet | `trekspanning()` en `TOOLS[...]` (TODO 1 en 3) |
| De **waarneming** gaat terug naar het model | `Observation: ...` achter het transcript (TODO 4) |
| **Harnas**: grenzen en stopregels om het model heen | `max_stappen`, het stopwoord (TODO 2) en de foutmeldingen |
| Autonomieniveau **toolaanroeper** | het model beslist welke tool en wanneer het klaar is |

## Bouwen

Open `mijn_agent.py`. Er staan vier TODO's:

1. **De tool.** Reken σ = F / A met A = π·d²/4, en geef een `{"fout": ...}` bij onzinnige invoer.
2. **Het stopwoord.** Laat het model ophouden vóór `Observation:`. Waarom dat nodig is, zie je bij de controle.
3. **De actie uitvoeren.** Zoek de regel `Action: {...}`, lees de JSON, roep de tool aan.
4. **De waarneming terugzetten.** Voeg `Observation: {...}` toe aan het transcript.

Probeer tussendoor: `python mijn_agent.py`. Controleer daarna:

```
python controleer.py
```

**Werkwijze B (met een coding-agent).** Vraag bijvoorbeeld: *"Vul alleen TODO 1 in mijn_agent.py in. Leg daarna in drie
zinnen uit wat je deed."* Lees de code, draai `controleer.py`, en ga dan pas naar TODO 2.

## Waarom het stopwoord? (de belangrijkste les van deze stap)

Een taalmodel schrijft gewoon door. Na `Action:` is de meest waarschijnlijke voortzetting... `Observation:` met
een getal dat er geloofwaardig uitziet. Zonder stopwoord verzint het model dus zijn eigen meetwaarde, en het
transcript ziet er correct uit. De controle test dat met een model dat `69,4 MPa` verzint (gerekend met A = d²).
Meer hierover in uitwerking 1.V, "de verzonnen waarneming".

## Probeer het met een echt model

```
python mijn_agent.py --model claudecode
```

Let op twee dingen: het antwoord is langer en vriendelijker dan dat van het nepmodel, maar het getal komt uit
jouw tool. En het model mag het formaat niet negeren; gebeurt dat toch, dan krijgt het een foutmelding als
waarneming en herstelt het zich meestal in de volgende stap.

## Valkuilen

- **A = d²** in plaats van π·d²/4: precies de fout uit het voorbeeld-TCD. De controle vangt hem.
- **`json.loads` faalt** omdat het model tekst om de JSON zet: zoek alleen het stuk tussen `{` en `}`.
- **De lus stopt nooit**: daarom is er `max_stappen`. Een agent zonder stopregel is geen agent maar een rekening.

## Verdieping (keuze)

- Uitwerking 1.V: de verzonnen waarneming, uitgebreid met meten.
- Vraag: wat gebeurt er als je de systeemprompt weglaat? En als je de tool een verkeerde naam geeft?

**Klaar?** Ga naar `stap_2/README.md`.
