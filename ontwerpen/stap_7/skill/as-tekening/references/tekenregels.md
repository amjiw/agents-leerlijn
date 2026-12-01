# Tekenregels voor de werktekening van een as (lesversie)

| Regel | Eis | Waarom |
|---|---|---|
| T1 | Titelblok met titel, tekeningnummer, materiaal, schaal, maateenheid, algemene toleranties (ISO 2768-m) en projectiesymbool | zonder nummer kan niemand naar de tekening verwijzen; zonder materiaal kan niemand hem maken |
| T2 | Stempel **CONCEPT** zolang de tekening niet door een mens is vrijgegeven | een gegenereerde tekening mag niet per ongeluk in de werkplaats belanden |
| T3 | Elke diameter (Ø) en elke segmentlengte staat als maat op de tekening; kettingmaten plus de totale lengte | de werkplaats meet niet in het model |
| T4 | Alles binnen het tekenkader (A3: 20–410 mm × 10–287 mm); kies anders een kleinere schaal | wat buiten het kader valt, wordt niet geprint |

Achtergrond:

- Europese projectie (symbool in het titelblok). De as is getekend in vooraanzicht met de hartlijn als streep-stippellijn.
- Spiebanen: gedeeltelijke doorsnede in het vooraanzicht plus een doorsnede (B–B, C–C) met de diepte t1.
- Afschuiningen als notitie ("2× 1 × 45°") en de algemene toleranties in het titelblok.
- De maatcontrole in `maak_tekening` meet elke maat terug in het 3D-model; deze Skill controleert de tekening zelf.
