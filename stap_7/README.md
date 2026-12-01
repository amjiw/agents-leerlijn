# Stap 7 – Skill, hook en harnasregister (hoofdstuk 7)

**Na deze stap**
- zit je werkwijze in een **Agent Skill** (`skill/tcd-feedback`) die ook Claude Code kan gebruiken;
- houdt een **hook** feedback met het verkeerde formaat tegen en geeft de agent één herkansing;
- staat elk harnasonderdeel in een **register** met de fout die het verhelpt, en kun je het effect meten.

Duur: 2 uur.

```
python agent.py --ablatie hook
Ablatie 'hook op het uitvoerformaat' (model nep-slordig)
                            met   zonder
  formaatfouten               0        2
  pogingen                    2        1
```

## Theorie in het kort → in je code

| Uit hoofdstuk 7 | In stap 7 |
|---|---|
| **Skill**: werkwijze, naslag en scripts in één map | `skill/tcd-feedback/` met `SKILL.md`, `references/` en `scripts/` |
| **De description** bepaalt wanneer een agent de Skill kiest | de regel `description:` in `SKILL.md` (TODO 2) |
| **Hook**: code die op een vast moment controleert, en kan tegenhouden | `controleer_feedback.py` (TODO 1), in `agent.py` en in Claude Code |
| **Routine en oordeel** scheiden | de laatste sectie van `SKILL.md` (TODO 3) |
| **Harnasregister** en **ablatie** | `harnas.json` en `python agent.py --ablatie ...` |

## Bouwen

1. **TODO 1** in `skill/tcd-feedback/scripts/controleer_feedback.py`: controleer het formaat (vier criteria, geldige
   oordelen, punten met sectie en bewijs).
2. **TODO 2** in `SKILL.md`: één of twee zinnen die zeggen wat de Skill doet en wanneer hij gebruikt moet worden.
3. **TODO 3** in `SKILL.md`: wat is routine (mag de agent), en wat blijft jouw oordeel?

```
python agent.py --ablatie hook
python agent.py --ablatie verificateur
python controleer.py
```

## De Skill en de hook in Claude Code

Kopieer de map `skill/tcd-feedback` naar `.claude/skills/` in je projectmap (of naar je persoonlijke skills-map).
Claude Code kiest de Skill dan zelf als je vraagt een TCD na te kijken. Wil je ook de hook? Zet de inhoud van
`voorbeeld_claude_settings.json` in `.claude/settings.json`. Elke keer dat Claude een bestand
`feedback_....json` schrijft, draait de controle. Bij een fout krijgt Claude de melding terug (exitcode 2) en
moet het opnieuw.

## Opdracht

1. Deel je Skill met een collega. Wat is onduidelijk in `SKILL.md`?
2. Voeg een eigen onderdeel aan `harnas.json` toe, met de fout die het verhelpt. Zet het uit en meet opnieuw:
   houdt het zijn plek?

## Valkuilen

- **Een harnasonderdeel zonder bewijs** is bijgeloof. Meet of het iets doet, of haal het weg.
- **Een hook die niets tegenhoudt** (altijd exitcode 0) geeft schijnzekerheid. Test hem met een foute invoer.

**Klaar?** Ga naar `stap_8/README.md`.
