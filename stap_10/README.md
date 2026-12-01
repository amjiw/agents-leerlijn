# Stap 10 – Naar de praktijk: batch, wachtrij, kosten en verbeterlus (hoofdstuk 10)

**Na deze stap** verwerkt je agent een map met TCD's met de hele keten: anonimiseren, beoordelen, verifiëren en
het formaat controleren. Alles komt in een wachtrij voor de docent. Je weet wat het per cohort kost, en je volgt
of de agent beter wordt. Duur: 2 uur, plus het pilotplan.

```
TCD                               R1            R2            R3            R4  meldingen  tokens
01_basis                voldoet niet  voldoet niet       voldoet  voldoet niet          0    7697
...
tcd_injectie            voldoet niet  voldoet niet       voldoet  voldoet niet          1    7702

Raming voor 240 TCD's (...): ... tokens in, ... uit; kosten ...
Overeenstemming agent-docent per maand (voorbeeldcorrecties): {'2026-09': 0.5, '2026-10': 1.0}
```

## Theorie in het kort → in je code

| Uit hoofdstuk 10 | In stap 10 |
|---|---|
| **Kosten meten** in plaats van schatten | tokens per TCD uit `model.GEBRUIK`, prijs uit `prijzen.json` |
| **Raming** per cohort | `raming()`: studenten x versies (TODO 2) |
| **Workflow** rond de agent | `batch.py`: map in, wachtrij uit (in n8n of een andere low-code-tool kan hetzelfde) |
| **De docent beslist** | status "wacht op docent", en `wachtrij.html` als overzicht |
| **Verbeterlus**: correcties worden testgevallen | `correcties_voorbeeld.json` en `overeenstemming_per_maand()` (TODO 3) |
| **Kosten verlagen** | de systeemprompt is bij elke aanroep gelijk: met prompt caching betaal je dat deel grotendeels niet opnieuw |

## Bouwen

Open `mijn_praktijk.py`. Er staan drie TODO's: kosten, raming en overeenstemming per maand.

```
python batch.py
python controleer.py
python batch.py --model claudecode --studenten 120 --versies 2
```

**Prijzen.** `prijzen.json` bevat geen echte prijzen. Vul de actuele prijs per miljoen tokens in uit de prijslijst
van je aanbieder of het contract van je hogeschool. Bij een abonnement of een lokaal model reken je de vaste
kosten apart.

## Opdracht: het pilotplan (één pagina)

1. **Doel**: wat moet de agent opleveren, en hoe meet je dat (de evaluatie uit stap 8)?
2. **Scope**: welke cursus, welk criterium, hoeveel studenten?
3. **Risico's**: uit stap 9, met je maatregelen.
4. **Wie beslist**: de docent over elk oordeel; wie over doorgaan of stoppen?
5. **Wanneer stop je**: bijvoorbeeld als de overeenstemming twee maanden onder de drempel blijft, of bij één gemiste
   fout die de student had moeten horen.

## Valkuilen

- **De demo is niet de praktijk.** Een echte map heeft scans, rare opmaak en ontbrekende secties. Begin klein.
- **Kosten per TCD lijken laag**, maar elke herkansing (hook), elke versie en elke student telt mee. Meet het.
- **Correcties niet bewaren** betekent dat de agent niet beter wordt en dat je niet weet of hij slechter wordt.

## Klaar

Je hebt in tien stappen één agent gebouwd die narekent, beoordeelt met de rubric, onthoudt, zichzelf controleert,
gemeten is, veilig is ingericht en een map verwerkt. Elke laag kun je uitleggen, uitzetten en meten.
