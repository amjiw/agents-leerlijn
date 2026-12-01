# Stap O10 – Naar de praktijk: één opdracht wordt een TCD, en elke student een eigen opdracht (hoofdstuk 10)

**Na deze stap** maak je met één opdracht een volledig TCD: optimaliseren, berekening, lager en spieën met bron,
FEM-verificatie met poort, tekening met controles, revisie en verantwoording. Alleen de vrijgave blijft open, want
die is voor een mens. Daarnaast maak je **voor elke student een eigen opdracht**, met een nakijkmodel voor de docent.
Duur: 2 uur, plus je eigen pilotplan.

```
python ontwerp_tcd.py
{"status": "klaar voor vrijgave door een mens", "massa_kg": 2.295, "optimum_kg": 2.295, ...}

python maak_varianten.py --aantal 5 --seed 2027
  student 01: 1.1 kW, 50 omw/min, S355J2, kettingwiel: d_min 23.1 mm, optimum 2.15 kg, lager 6205
  student 02: 1.5 kW, 40 omw/min, C45, kettingwiel: d_min 26.5 mm, optimum 3.392 kg, lager 6207
  ...
```

## Theorie in het kort → in je code

| Uit hoofdstuk 10 | In deze stap |
|---|---|
| Van demo naar **werkstroom**: vaste keten, vaste controles | `ontwerp_tcd.keten()`: elke stap uit het spoor achter elkaar |
| **Verantwoording**: wat deed het model, wat deed code | hoofdstuk 10 van het TCD: per stap "model" of "code", tokens, tijd |
| **Kosten** meten en ramen | tokens per opdracht maal je eigen prijzen (`prijzen.json`; bewust leeg) |
| **Reproduceerbaar**: zelfde invoer, zelfde uitkomst | `maak_variant(seed, nr)`: dezelfde seed geeft dezelfde opdrachten (TODO 1) |
| Waarde voor het onderwijs | unieke opdrachten met nakijkmodel (TODO 2): geen overschrijven, wel vergelijken |

## Bouwen

1. **`maak_variant(seed, nr)`.** Kies de getallen voor student nr met een eigen, reproduceerbare toevalsgenerator.
2. **`nakijkregel(opd)`.** d<sub>min</sub>, het optimum en het lager voor de docent. Een variant zonder haalbaar ontwerp
   wordt niet uitgedeeld.

```
python controleer.py
python maak_varianten.py --aantal 30 --seed 2027        varianten/opdracht_01.json ... en nakijkmodel.csv/.html
python ontwerp_tcd.py --opdracht varianten/opdracht_03.json --map uitvoer/student_03
python ontwerp_tcd.py --model claudecode
```

## In je onderwijs

- **Unieke opdrachten.** Elke student rekent aan zijn eigen as. Het nakijkmodel geeft per student d<sub>min</sub>, het
  lager en de lichtste haalbare as. Wie dichter bij het optimum komt, heeft beter geoptimaliseerd.
- **De agent als sparringpartner, niet als invuller.** Laat studenten hun eigen TCD vergelijken met het TCD van de
  agent: waar verschillen ze, en wie heeft gelijk? Het TCD van de agent heeft overal het label *concept* en wordt
  nooit vrijgegeven zonder mens.
- **Beoordelen.** De TCD's van studenten kun je met het spoor Beoordelen (B4–B10) laten voorbeoordelen. Zo sluiten de
  twee sporen op elkaar aan: de ene agent ontwerpt, de andere controleert, en de docent beslist.

## Opdracht: je pilotplan (één pagina)

1. Welk vak, welke opdracht, hoeveel studenten?
2. Wat meet je (O8): juist, afstand tot het optimum, tijd van de docent?
3. Risico's (O9): wat mag de agent niet, wie geeft vrij, waar staan de gegevens?
4. Kosten (O10): tokens per opdracht maal je eigen prijs, of een abonnement.
5. Wanneer stop je, en wanneer schaal je op?

## Valkuilen

- **Het TCD van de agent uitdelen als voorbeeld zonder controle.** Het is een concept; lees het eerst.
- **Prijzen uit je hoofd invullen.** Kijk ze op bij je aanbieder of je hogeschool, en zet de datum erbij.

Je hebt het spoor Ontwerpen afgerond. Je agent ontwerpt, rekent, tekent, onthoudt, laat zich verifiëren, houdt zich
aan regels, wordt gemeten, is veilig ingericht en levert een TCD op. Het model doet daarbij alleen wat een model goed
kan: kiezen.
