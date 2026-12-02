# Ontwerpregels aandrijfassen (lesmateriaal agents-leerlijn)

Bron: samengesteld voor de agents-leerlijn uit gangbare ontwerpregels voor assen. Controleer voor echt werk met een
handboek voor machineonderdelen en de gegevens van de leverancier.

## Levensduur van lagers in een rollenbaan

Een rollenbaan in continubedrijf (twee ploegen, tien jaar) vraagt een nominale levensduur L10h van minstens
50 000 uur. Voor groefkogellagers geldt L10h = (C / P)^3 · 10^6 / (60 · n), met C het dynamisch draaggetal, P de
equivalente lagerbelasting en n het toerental in omw/min. Zonder axiale last is P gelijk aan de radiale lagerreactie.
Kies het lichtste lager met de boring van de as dat de eis haalt.

## Spieverbinding

Gebruik passende spieën volgens DIN 6885 vorm A. De spiebreedte b en hoogte h volgen uit de asdiameter. De diepte van
de spiebaan in de as is t1. De spielengte is ongeveer de naaflengte min 5 tot 10 mm, en de spiebaan ligt minstens 1 mm
binnen het segment.

## Schouders en afschuiningen

Een naaf (kettingwiel, koppeling) ligt axiaal vast tegen een schouder van minstens 1,5 mm hoog. Een lager ligt tegen
een schouder van minstens 2 mm hoog (eis E6): de binnenring heeft een afronding van ongeveer 1 mm, en daarnaast moet
een vlak aanlegvlak overblijven. De holle afronding in de schouder is hoogstens de halve schouderhoogte en kleiner
dan de afronding van het lager. Voor echt werk: neem de minimale aanlegdiameter d_a uit de catalogus van de
leverancier. Asuiteinden krijgen een afschuining van 1 × 45° zodat naven en lagers er zonder beschadiging overheen
schuiven.

## Toelaatbare spanning

Voor een eerste statische toets is de toelaatbare spanning de vloeigrens gedeeld door de veiligheidsfactor (meestal
2). Toets de von Mises-spanning in elke doorsnede, ook waar alleen koppel loopt. Vermoeiing (wisselende buiging en de
kerf van een spiebaan of schouder) vraagt een aparte toets.

## Doorbuiging en hoekverdraaiing

Een kettingaandrijving loopt goed als de doorbuiging onder het kettingwiel hoogstens 0,1 mm is. Groefkogellagers
verdragen een kleine scheefstand; houd in dit lesvoorbeeld de hoekverdraaiing van de as in een lager onder 0,001 rad.
Buigend moment en reactiekrachten volgen uit een handberekening; doorbuiging en hoekverdraaiing uit een balkmodel.

## Belastinggevallen

- Kettingwiel: radiale kracht F = 2 · T / d.
- Riemschijf: de voorspanning van de riem verhoogt de askracht; reken met F = 2,5 · 2 · T / d.
- Tandwiel (rechte vertanding, ingrijphoek 20°): tangentiaal Ft = 2 · T / d, radiaal Fr = Ft · tan 20°; resulterende
  askracht F = Ft / cos 20°.

## Bewaren en revisies

Een wijziging aan een vrijgegeven of besproken ontwerp krijgt een nieuwe revisieletter (A, B, C, ...) met datum, reden
en de lijst van gewijzigde maten. Een eerdere revisie wordt nooit overschreven.
