# Stap 0 – Opstart: je eerste vraag aan een taalmodel

**Na deze stap** staat je computer klaar en heb je een taalmodel een vraag gesteld vanuit je eigen code.
Duur: ongeveer 1 uur (het meeste is installeren).

## 1. Installeren

1. **Python 3.12** via python.org. Vink bij de installatie op Windows **"Add python.exe to PATH"** aan.
2. **Een editor**, bijvoorbeeld Visual Studio Code, met de Python-extensie.
3. **De map `leerlijn`** uitpakken op een plek die je terugvindt, bijvoorbeeld `Documenten/leerlijn`.
4. Open een terminal in die map (in VS Code: *Terminal → New Terminal*) en installeer twee bibliotheken:
   `pip install mcp anthropic`. De eerste heb je in stap 3 nodig, de tweede alleen als je Claude via de API gebruikt.
5. Optioneel, voor werkwijze B en voor het abonnement-model: **Claude Code** (zie de installatie-instructie van Anthropic),
   daarna één keer `claude` starten en inloggen.

## 2. Controleren

```
cd stap_0
python controleer_omgeving.py
```

Alles OK? Dan draai je je eerste aanroep:

```
python hallo_model.py
```

Het nepmodel antwoordt dat het niets weet. Dat klopt: het is gewone code. Probeer nu een echt model, als je
dat hebt:

```
python hallo_model.py --model claudecode
python controleer_omgeving.py --model claudecode
```

## 3. Wat er gebeurt (theorie in het kort)

| Begrip | Waar je het ziet |
|---|---|
| **Systeemprompt**: de vaste instructie die het model bij elke vraag krijgt | `SYSTEEM` in `hallo_model.py` |
| **Tokens**: stukjes tekst waarin het model rekent; je betaalt per token | `GEBRUIK` na afloop: tokens in en uit |
| **Backend**: welk model er antwoordt; je code blijft gelijk | `--model ...` en `gedeeld/model.py` |
| **Nepmodel**: code die doet alsof, om gratis en voorspelbaar te testen | `gedeeld/nepmodel.py` |

Kijk één keer in `gedeeld/model.py`. Je hoeft het niet te begrijpen, maar zie dat er maar één functie is die
je agent gebruikt: `vraag(systeem, tekst, stop)`. Alles wat je in de volgende stappen bouwt, roept die aan.

## Valkuilen

- *"python wordt niet herkend"*: PATH is niet aangevinkt. Installeer Python opnieuw met het vinkje.
- *Foutmelding over een API-sleutel*: de API-route heeft een sleutel in de omgevingsvariabele `ANTHROPIC_API_KEY`
  nodig. Zet een sleutel nooit in je code of in een bestand dat je deelt.
- *Claude Code vraagt om in te loggen*: start eerst `claude` in een terminal en log in.

**Klaar?** Ga naar `stap_1/README.md`.
