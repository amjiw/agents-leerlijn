# Stap 2 – Welk model? Meten in plaats van gokken (hoofdstuk 2)

**Na deze stap** draait je agent op elk model dat je kiest, en meet je met een minitoets van tien vragen welk
model het best past: score, of het de tool gebruikt, tokens en tijd. Duur: 1 tot 2 uur.

```
model                                   score  met tool  tokens/vraag  s/vraag
nep                                      100%      100%           155      0.0
nep-gokker                                 0%        0%            45      0.0
claudecode                               100%      100%          ...       ...
```

## Theorie in het kort → in je code

| Uit hoofdstuk 2 | In stap 2 |
|---|---|
| Het **model is het brein**; je agent (lus en tools) blijft gelijk | `agent.py` is je agent uit stap 1, ongewijzigd |
| **Tokens** bepalen kosten en snelheid | kolommen *tokens/vraag* en *s/vraag* |
| Een groter of **redeneermodel** is niet altijd beter: meet het | de toets draait elk model op dezelfde tien vragen |
| **Lokaal of cloud** is ook een keuze over privacy en kosten | `--model openai:...@http://127.0.0.1:11434/v1` (Ollama) |
| **Eén run zegt weinig**: modellen antwoorden niet altijd hetzelfde | `--runs 3` |
| De **referentie** moet onafhankelijk zijn van wat je test | `referentie()` rekent zelf, niet met de tool van de agent |

## Bouwen

`agent.py` is de uitwerking van stap 1. Wil je je eigen versie gebruiken, kopieer dan je `mijn_agent.py` uit
stap 1 hierheen als `agent.py`.

Open `mijn_vergelijk.py`. Er staan drie TODO's:

1. **Het getal uit het antwoord halen.** Een model schrijft "de spanning is 88,4 MPa" of "σ = 88.4 MPa". Pak het
   laatste getal vóór "MPa", met komma of punt.
2. **Goed of fout.** Binnen 1 % van de referentie is goed. Geen getal gevonden is fout.
3. **Een echt model erbij** (na de controle).

```
python controleer.py
python mijn_vergelijk.py --modellen nep nep-gokker claudecode
```

## Wat de nep-gokker laat zien

De gokker slaat de tool over en rekent "uit zijn hoofd" met A = d². Zijn antwoorden klinken even zeker als die van
het goede model. Alleen de kolom *met tool* en de score verraden hem. Daarom meet je in hoofdstuk 8 niet alleen
het eindantwoord maar ook het **traject**: welke tools zijn aangeroepen?

## Opdracht

1. Vergelijk minstens twee echte modellen, bijvoorbeeld een groot en een klein model, of cloud en lokaal.
   Draai elk drie keer (`--runs 3`).
2. Schrijf je keuze voor je agent in drie zinnen op: welk model, waarom, en wat het per vraag kost.
3. Bewaar `resultaten.json`: in hoofdstuk 8 bouw je hierop verder.

## Valkuilen

- **Een correct getal dat de toets niet kan lezen telt als fout.** Dat is terecht: je agent moet een bruikbaar
  antwoord geven. Pas liever je systeemprompt aan ("noem het getal met de eenheid MPa") dan de toets.
- **Een klein lokaal model negeert het formaat.** Dat zie je aan *met tool* = 0 %. Probeer een duidelijker
  systeemprompt, of concludeer dat dit model niet geschikt is als agent.
- **De referentie uit dezelfde tool halen** als de agent gebruikt: dan test je niets. Reken de referentie apart.

## Verdieping (keuze)

- Uitwerking 2.V: modellen vergelijken op warmtewisselaarvragen, met een rekenkern die zichzelf controleert.

**Klaar?** Ga naar `stap_3/README.md`.
