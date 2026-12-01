# Stap 4 – Context en kennis: beoordelen met de rubric (hoofdstuk 4)

**Na deze stap** haalt je agent de rubric op uit een kleine kennisbank en geeft hij per criterium (R1 tot en met R4)
een oordeel, met bij elk punt het bewijs. Het antwoord is JSON, zodat code er in de volgende stappen mee verder kan.
Duur: 2 uur.

```
R1: voldoet niet
   sectie 3: staat '69,4 MPa', moet '88,4 MPa'  [bewijs: trekspanning: 88.4 MPa]
R2: voldoet niet
   sectie 4: staat '355 MPa', moet '235 MPa'  [bewijs: materiaal S235JR: 235 MPa]
R3: voldoet
R4: voldoet niet
```

**Vanaf nu staan de lus en de gereedschapskist in `gedeeld/`** (`lus.py`, `tools.py`). Je hebt ze in stap 1–3 zelf
gebouwd. Elke volgende stap voegt één laag toe.

## Theorie in het kort → in je code

| Uit hoofdstuk 4 | In stap 4 |
|---|---|
| **Context engineering**: wat moet het model zien, en wanneer? | de rubric komt pas in beeld als de agent `zoek_kennis` aanroept |
| **Passages met metadata** (bron, kop) | `knip()` in `mijn_kennis.py` |
| **Ophalen (retrieval)** in plaats van alles in de prompt | `zoek()`: de beste k passages |
| **Filteren op metadata** | `zoek(vraag, bron="rubric")` |
| **Gestructureerde uitvoer** | het JSON-formaat in `gedeeld/feedback.py` |
| **Data is geen instructie** | de regel in de systeemprompt; in stap 9 maak je het hard in code |

## Bouwen

Open `mijn_kennis.py`. Het knippen is al klaar. Er staan twee TODO's:

1. **`score`**: hoeveel woorden uit de vraag staan in de passage? Woorden in het kopje tellen dubbel.
2. **`zoek`**: filter op bron, sorteer op score en geef de beste k terug.

```
python agent.py
python controleer.py
```

## Opdracht

Draai de agent met een echt model (`--model claudecode`). Kijk in de uitvoer welke passages het model ophaalt.
Zet daarna `k=1` en daarna `k=10` in `zoek()`: verandert het oordeel? Noteer welke fouten **contextfouten** waren
(het model zag de verkeerde of te weinig tekst) en hoe je ze oploste.

## Valkuilen

- **Alles in de prompt zetten** werkt bij drie documenten, niet bij dertig. Leer nu het ophalen.
- **Een te vage zoekvraag** levert de verkeerde passage op. Kijk in het transcript wat er terugkwam.
- **Embeddings** zijn niet nodig voor een handvol documenten. Woorden tellen is uitlegbaar. Embeddings zijn een
  verdieping (uitwerking 4.V).

**Klaar?** Ga naar `stap_5/README.md`.
