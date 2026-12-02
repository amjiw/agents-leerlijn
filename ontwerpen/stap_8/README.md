# Stap O8 – Optimaliseren en evalueren: hoe goed is je agent? (hoofdstuk 8)

**Na deze stap** zoekt je agent de **lichtste as binnen alle eisen**. Hij kiest de lagerboring (en daarmee het lager uit
de catalogus), de boring van kettingwiel en koppeling en de diameter van het tussenstuk; de tool `evalueer_ontwerp`
rekent elk voorstel door. Daarna **meet** je de agent op acht opdrachten tegen het systematische optimum (alle 780
combinaties afgezocht). Het TCD krijgt hoofdstuk 8. Duur: 2 uur.

```
python evalueer.py
model                     juist      gap  evaluaties   (systematisch: 780 evaluaties per opdracht)
nep                        100%    0.1 %        15.6
nep-gokker                   0%        -         0.0
```

## Theorie in het kort → in je code

| Uit hoofdstuk 8 | In deze stap |
|---|---|
| Een **evaluatieset** met een bekend goed antwoord | `evalset.json`: acht varianten (licht, zwaar, traag, klein wiel, S355, tandwiel, riemschijf) |
| De **referentie** komt niet van een model | `ontwerpruimte.optimum()`: alle combinaties afzoeken |
| Meet meer dan "goed of fout": **kwaliteit, kosten, traject** | juist, afstand tot het optimum (gap) en het aantal evaluaties (`mijn_evaluatie.py`) |
| **"Niets voorstellen"** kan het goede antwoord zijn | bij de riemschijf bestaat geen haalbaar ontwerp; een agent die toch iets voorstelt, is fout |
| Vertrouw het eindantwoord niet | `zoek()` rekent het voorstel van de agent opnieuw door |

## De ontwerpruimte (`kern/ontwerpruimte.py`)

| Keuze | Opties | Eisen die ervan afhangen |
|---|---|---|
| lagerboring | 25, 30, 35, 40 mm (lager uit de catalogus) | levensduur ≥ 50 000 h, montage |
| kettingwielboring | 30, 35, 40 mm | spie volgens norm, schouder, montage |
| koppelingsboring | 20, 22, 25, 28, 30 mm | sterkte (volle koppel + spiebaan!), montage |
| tussenstuk | Ø27 … Ø39 mm | sterkte, doorbuiging ≤ 0,1 mm, hoek ≤ 0,001 rad |

Doel: zo licht mogelijk (as plus twee lagers). Voor de basisopdracht vindt de systematische methode 2,295 kg (lager
6205, tussenstuk Ø32) tegen 2,674 kg voor het ontwerp uit stap O3: 14 % lichter. Met lager 6205 (boring 25)
is Ø32 ruim genoeg voor de lagerschouder van eis E6 (3,5 mm).

## Bouwen

1. **`score`.** Juist of fout, en de afstand tot het optimum in procenten.
2. **`samenvatting`.** Percentage juist, gemiddelde gap en het gemiddelde aantal evaluaties.

```
python controleer.py
python agent.py                     de zoektocht voor de actuele opdracht, met grafiek in het TCD
python evalueer.py                  de evaluatie (schrijft ook naar het TCD bij de volgende  python agent.py)
python evalueer.py --modellen nep claudecode
```

## Wat valt op?

- **Een goede agent leest de schendingen.** Bij de zware variant (1,5 kW) geeft het ontwerp uit O3
  "S: von Mises 223 MPa bij x = 306.25 mm > toelaatbaar 215 MPa": de koppelingstap is te dun. De nep-agent herstelt
  dan precies die keuze. Zo vindt hij in ongeveer 14 evaluaties wat de systematische
  methode in 780 vindt.
- **Bij het tandwiel blijft hij 0,4 % boven het optimum steken.** Hij zoekt lokaal, één keuze tegelijk. Dat is
  bijna altijd goed genoeg, maar het is niet het optimum. De evaluatie laat het zien; het eindantwoord niet.
- **De riemschijf heeft geen oplossing.** Dat is dezelfde conclusie als in stap O6, nu door de hele ontwerpruimte af
  te zoeken. Het juiste antwoord is "geen haalbaar ontwerp", met de reden.

## Voor het onderwijs

Laat studenten zelf de as optimaliseren en vergelijk met de agent en het systematische optimum. Wie zit het dichtst
bij, en met hoeveel "evaluaties"? Zo wordt optimaliseren een meetbare vaardigheid.

**Klaar?** Ga naar `../stap_9/README.md`.
