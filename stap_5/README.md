# Stap 5 – Geheugen: feedback die meegroeit (hoofdstuk 5)

**Na deze stap** onthoudt je agent per student wat hij over versie 0.1 zei. Bij versie 1.0 meldt hij wat is
opgevolgd. Hij bewaart geen punten zonder bewijs en vergeet na de bewaartermijn. Duur: 1,5 uur.

```
=== Opgevolgd? ===
  R1 sectie 3: opgelost
  R2 sectie 4: niet opgelost
  R4 sectie 6: niet opgelost
```

## Theorie in het kort → in je code

| Uit hoofdstuk 5 | In stap 5 |
|---|---|
| **Episodisch** geheugen: wat er gebeurde | per versie de beoordeling, in `geheugen/<student>.json` |
| **Semantisch** geheugen: vaste kennis | de rubric en richtlijn in de kennisbank (stap 4), niet in het geheugen |
| **Procedureel** geheugen: de werkwijze | de systeemprompt, en straks de Skill (stap 7) |
| **Namespace**: van wie is het geheugen? | één bestand per student |
| **Validatie vóór opslaan** | `bewaar()` laat punten zonder bewijs weg (TODO 1) |
| **Vergeten** hoort erbij (AVG) | `wis()` met een bewaartermijn (TODO 3) |
| **De code vergelijkt, niet het model** | `vergelijk()` (TODO 2) |

## Bouwen

Open `mijn_geheugen.py`. Er staan drie TODO's: punten zonder bewijs weglaten, vergelijken, en wissen na de
bewaartermijn.

```
python agent.py
python controleer.py
```

## Opdracht

1. Bepaal voor je eigen onderwijs: wat bewaar je per student, hoe lang, en wie mag het zien? Schrijf de
   bewaartermijn op en leg hem voor aan je privacyfunctionaris.
2. Probeer met een echt model: de eerdere feedback gaat als context mee. Neemt het model een fout uit versie 0.1
   over, terwijl die in 1.0 is opgelost? Daarom doet de code de vergelijking.
3. Maak voor je eigen prototype een kort instructiebestand, een voortgangslog en een takenlijst (hoofdstuk 5:
   de map als geheugen). Start een nieuwe sessie: kan die verder waar je was?

## Valkuilen

- **Alles bewaren** is makkelijk en fout: een onbewezen oordeel werkt dan door, en je bewaart meer persoonsgegevens
  dan nodig.
- **Het model laten vergelijken** levert een mooi verhaal op, maar niet altijd een juist verhaal. Laat de code het
  doen.

**Klaar?** Ga naar `stap_6/README.md`.
