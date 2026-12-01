---
name: as-tekening
description: Werktekening van een getrapte as maken en controleren volgens de Nederlandse tekenregels (titelblok, CONCEPT-stempel, alle diameters en lengtes bemaat, binnen het kader). Gebruik bij het maken, aanpassen of beoordelen van een astekening (tekening.svg met ontwerp.json).
---

# Werktekening van een as

## Werkwijze

1. Maak de tekening met de tool `maak_tekening`. Vul **titel** en **tekeningnummer** uit de opdracht in.
2. Laat de **schaal** leeg (automatisch passend), tenzij de opdracht een schaal voorschrijft. Kies anders de grootste
   schaal uit de reeks 2:1, 1:1, 1:2, 1:2,5, 1:5, 1:10 waarbij de as binnen het kader past.
3. Controleer met `python scripts/controleer_tekening.py <ontwerpmap>`. Alle regels T1–T4 moeten OK zijn.
4. Wordt de tekening afgekeurd, herstel dan precies wat de melding noemt en maak hem opnieuw.
5. Een tekening blijft **CONCEPT** tot een mens hem vrijgeeft. Haal het stempel nooit zelf weg.

## Regels

Zie `references/tekenregels.md` voor de regels T1–T4 en de achtergrond (titelblok, projectie, bemating, kader).

## Wat deze Skill niet doet

- Maten bedenken: alle maten komen uit `ontwerp.json` (het gebouwde model).
- Een tekening vrijgeven: dat doet een mens (stap O9).
