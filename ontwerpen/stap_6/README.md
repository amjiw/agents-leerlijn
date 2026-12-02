# Stap O6 – Orkestratie: belastinggeval, FEM-verificatie en een poort (hoofdstuk 6)

**Na deze stap** kies je een belastinggeval (kettingwiel, riemschijf of tandwiel). De ontwerpagent ontwerpt de as
daarvoor; een **tweede agent** rekent het ontwerp na met een balkmodel (FEM). Een **poort in code** beslist of het
ontwerp doorgaat of naar de docent gaat. Het TCD krijgt hoofdstuk 6 met momentenlijn, doorbuiging en het oordeel.
Duur: 2 uur.

```
python agent.py --belastinggeval kettingwiel   -> FEM = hand (RA 2865 N), doorbuiging 0,037 mm, hoek 0,00082 rad -> akkoord
python agent.py --belastinggeval tandwiel      -> doorbuiging 0,040 mm, hoek 0,00087 rad                      -> akkoord
python agent.py --belastinggeval riemschijf    -> sterk genoeg (onder het wiel 116 MPa), doorbuiging 0,093 mm, maar hoek 0,0021 rad -> naar de docent
```

## Theorie in het kort → in je code

| Uit hoofdstuk 6 | In deze stap |
|---|---|
| **Meer agenten** met elk een eigen rol en eigen tools | ontwerpagent (`ontwerptools`) en verificatie-agent (`mijn_fem.TOOLS`) in `agent.py` |
| Een tweede agent alleen bij **aantoonbare winst** | FEM geeft doorbuiging en hoekverdraaiing, die de handberekening niet geeft |
| **Orkestratie** in code: wie wanneer, met welke invoer | `orkestreer()` |
| **Mens in de lus**: een poort die bij twijfel stopt | `poort()`: alleen door als de agent akkoord is én de FEM-uitkomst alle eisen haalt |
| Vertrouw een oordeel niet blind, ook niet van een agent | `--model nep-gokker` zegt "akkoord" zonder te kijken; de poort houdt hem tegen |

## Bouwen

1. **`element_stijfheid(EI, L)`.** De 4×4-matrix van een balkelement. De rest van het FEM-model (knopen, assembleren,
   randvoorwaarden, oplossen) staat in `kern/balk.py`; lees het als je wilt zien hoe het werkt.
2. **`vergelijk(hand, fem)`.** Verschil in procenten per grootheid, akkoord bij hoogstens 2 %.

```
python controleer.py
python agent.py --belastinggeval riemschijf
python agent.py --model claudecode --belastinggeval tandwiel
```

## Wat valt op?

- **De handberekening en FEM zijn het eens** over reactiekrachten en moment (< 0,1 %). Dat is de verificatie: twee
  onafhankelijke methoden, dezelfde uitkomst.
- **FEM vindt wat de handberekening niet kan vinden.** Bij de riemschijf is de as sterk genoeg (σ<sub>v</sub> onder het wiel 116 MPa,
  hoogste waarde 163 MPa in de koppelingstap, toelaatbaar 215 MPa), maar te slap: de scheefstand in lager A is twee keer te groot (de doorbuiging haalt de grens net). Dat los je niet op
  met een iets dikkere as. Een kortere lagerafstand, een grotere boring of een ander lagertype kan wel. Dat is een
  ontwerpbeslissing voor de docent of de student, niet voor de agent.
- **Een montage-eis verandert de stijfheid.** Met het oude tussenstuk Ø32 faalde het tandwiel op 1 % (hoek 0,00101 rad);
  Claude keurde het toen als verificatie-agent ook af, met de vergelijking hand/FEM (0,02 %) erbij. Eis E6 (een
  lagerschouder van minstens 2 mm) maakte het tussenstuk Ø34, en nu is de hoek 0,00087 rad: akkoord. Draai na elke
  wijziging de hele keten opnieuw; een eis werkt vaak door op plaatsen waar je hem niet verwacht.

## Valkuilen

- **De poort aan het model overlaten** ("als het model akkoord zegt, is het goed"). De poort leest zelf de
  tooluitkomst.
- **Een tweede agent die hetzelfde doet als de eerste.** Dan betaal je twee keer en leer je niets. Hier rekent hij
  met een andere methode en toetst hij andere eisen.

**Klaar?** Ga naar `../stap_7/README.md`.
