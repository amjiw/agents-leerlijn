# Stap 6 – Beoordelaar, verificateur en docentpoort (hoofdstuk 6)

**Na deze stap** heeft je agent drie rollen. De beoordelaar (het model) schrijft een concept. De verificateur (code)
schrapt elk punt met een getal dat nergens uit een tool of het TCD komt. De docent beslist of er iets naar de
student gaat. Duur: 1,5 uur.

```
python agent.py --model nep-verzinner

=== Verificateur: 1 punt(en) geschrapt ===
  R2 sectie 4: moet: 250.0 komt in geen enkele tooluitkomst of TCD-tekst voor
Concept naar de student sturen? (j/n) n
Besluit van de docent: afgewezen -> er gaat niets naar de student
```

## Theorie in het kort → in je code

| Uit hoofdstuk 6 | In stap 6 |
|---|---|
| **Rollen verdelen**: wie plant, wie oordeelt, wie controleert? | beoordelaar (model), verificateur (code), docent (mens) |
| **Bewijs terugzoeken** | `verifieer_punt()`: elk getal moet in een waarneming staan |
| **Goedkeuringspoort** (human in the loop) | `poort()`: zonder "j" gaat er niets naar de student |
| **Begin met één agent**, splits pas bij aantoonbare winst | de verificateur is code, geen tweede model; meet in stap 8 of een tweede model meer vindt |

## Bouwen

Open `mijn_verificatie.py`. Er staan twee TODO's:

1. **`getallen`**: alle getallen uit een tekst, maar niet de cijfers in codes als R1, E2 of S235JR.
2. **`verifieer_punt`**: komt elk getal uit "staat" en "moet" voor in een waarneming?

```
python agent.py --model nep-verzinner
python controleer.py
```

## Opdracht

1. Teken de stroom van deze stap als architectuur: wie doet wat, en waar beslist de docent?
2. Bedenk een verzonnen punt dat de verificateur **niet** vangt (bijvoorbeeld een bewering zonder getal). Wat
   zou je toevoegen? Een tweede model als verificateur is een optie, maar kost meer. Wanneer is dat het waard?

## Valkuilen

- **Een tweede agent omdat het kan.** Elke extra rol kost tokens en maakt fouten moeilijker te volgen. Houd hem
  alleen als hij aantoonbaar iets toevoegt.
- **Een poort die je wegklikt** is geen poort. Laat de docent het concept echt zien voordat hij beslist.

**Klaar?** Ga naar `stap_7/README.md`.
