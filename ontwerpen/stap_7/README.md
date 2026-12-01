# Stap O7 – Skill, hook en harnas: tekenregels die zich laten afdwingen (hoofdstuk 7)

**Na deze stap** kent je agent de tekenregels als **Skill** (`skill/as-tekening/`), en een **hook** controleert elke
tekening die hij maakt. Een tekening met een leeg titelblok of een schaal die buiten het kader valt, komt niet in het
TCD: de agent krijgt de afkeuring als waarneming en herstelt. Het **harnasregister** (`harnas.json`) zegt welke
waarborgen er zijn en waarom; met een **ablatie** meet je wat ze doen. Hoofdstuk 7 van het TCD is dan gevuld.
Duur: 2 uur.

```
python agent.py --ablatie
alles aan              fouten in de eindtekening: 0  (-), pogingen: 2
zonder hook (H6)       fouten in de eindtekening: 2  (T1, T4), pogingen: 1
zonder Skill (H7)      fouten in de eindtekening: 0  (-), pogingen: 2
```

## Theorie in het kort → in je code

| Uit hoofdstuk 7 | In deze stap |
|---|---|
| Een **Skill** = werkwijze + referenties + scripts in een map, die een agent laadt als hij ze nodig heeft | `skill/as-tekening/SKILL.md`, `references/tekenregels.md`, `scripts/controleer_tekening.py` |
| Een **hook** draait automatisch na een actie en kan die afkeuren | `hook()` in `agent.py` (na elke `maak_tekening`); in Claude Code: `--hook` met exitcode 2 |
| **Harnas** = alles om het model heen dat gedrag stuurt en bewaakt | `harnas.json`: H1–H7, elk met aanleiding |
| Meet wat een harnasonderdeel doet (**ablatie**) | `ablatie()`: dezelfde agent met en zonder H6/H7 |
| Regels in **code** zijn afdwingbaar; regels in de **prompt** zijn een verzoek | de hook (H6) maakt het verschil; de Skill (H7) helpt een echt model de regels te kennen |

## Bouwen

Open `skill/as-tekening/scripts/controleer_tekening.py`:

1. **`regel_maten`.** Staat elke diameter (Ø..) en elke segmentlengte uit `ontwerp.json` op de tekening?
2. **`regel_kader`.** Liggen alle coördinaten binnen het tekenkader?

```
python controleer.py
python agent.py --model nep-slordig      zie de afkeuring en het herstel
python agent.py --ablatie
python skill/as-tekening/scripts/controleer_tekening.py ../mijn_ontwerp     de controle los
```

## In Claude Code

Kopieer `skill/as-tekening` naar `.claude/skills/` van je project; Claude Code laadt de Skill als je om een
astekening vraagt. De hook staat in `voorbeeld_claude_settings.json` (PostToolUse op Write/Edit): schrijft Claude een
`tekening.svg` die niet aan de regels voldoet, dan krijgt hij de melding terug en moet hij herstellen.

## Wat valt op?

- **Zonder hook blijft de fout in de tekening staan.** De slordige agent rapporteert "klaar", en het TCD bevat een
  tekening die buiten het kader loopt zonder tekeningnummer.
- **De Skill doet bij het nepmodel niets.** Het nepmodel leest geen prompt; een echt model wel. Meet dat zelf met
  `--ablatie --model claudecode`. Dat is de eerlijke les van een ablatie: je ziet pas wat een onderdeel doet als je
  het meet, en de uitkomst hangt af van het model.

## Valkuilen

- **Alles in de Skill zetten wat ook een controle kan zijn.** Een regel die je kunt toetsen, hoort in een script.
- **Een harnas dat groeit zonder register.** Na een jaar weet niemand meer waarom een regel er staat. Noteer bij
  elke waarborg de aanleiding.

**Klaar?** Ga naar `../stap_8/README.md`.
