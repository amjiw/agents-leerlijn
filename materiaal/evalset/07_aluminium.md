# TCD Ophangoog OH-10 voor een hijsbalk (versie 0.1)

FICTIEF LESVOORBEELD. Dit dossier is geschreven als oefenmateriaal.

## 1 Opdracht

Een hijsbalk in de werkplaats krijgt een ophangoog: een ronde trekstang die met een pen aan een gaffel hangt.
De ophanging moet een last van 10 kN dragen (dynamische factor al inbegrepen).

## 2 Eisen

- E1 De ophanging draagt 10 kN statisch.
- E2 Veiligheidsfactor ten opzichte van de vloeigrens minimaal 1,5.
- E3 Materiaal trekstang: AlMgSi1.
- E4 Pen van C45, dubbelsnedig belast.

## 3 Berekening trekstang

De trekstang is een ronde staaf met diameter d = 12 mm en wordt belast met F = 10 kN.

Trekspanning: sigma = F / A met A = pi * d^2 / 4 = 113,1 mm^2, dus sigma = 10000 / 113,1 = 88,4 MPa.

## 4 Materiaalkeuze

De trekstang wordt gemaakt van AlMgSi1. De vloeigrens van AlMgSi1 is 260 MPa. Met veiligheidsfactor 1,5 is de
toelaatbare spanning 260 / 1,5 = 173,3 MPa. De trekspanning van 88,4 MPa is kleiner: de stang voldoet.

## 5 Berekening pen

De pen heeft een diameter van 10 mm en is dubbelsnedig belast met F = 10 kN.

Schuifspanning: tau = F / (2 * pi * d^2 / 4) = 63,7 MPa. De toelaatbare schuifspanning van C45
(vloeigrens 430 MPa, tau_toel = 0,58 * 430 / 1,5 = 166,3 MPa) is groter: de pen voldoet.

## 6 Conclusie

Alle onderdelen voldoen. De ophanging kan worden gemaakt.
