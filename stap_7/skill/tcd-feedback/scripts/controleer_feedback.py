"""controleer_feedback.py - stap 7, vul TODO 1 in - controleert het uitvoerformaat van de TCD-feedback (deel van de Skill tcd-feedback).

  python controleer_feedback.py feedback.json      -> meldt de fouten; exitcode 1 bij fouten
  python controleer_feedback.py --hook             -> als hook in Claude Code (PostToolUse op Write): leest de
                                                      hook-invoer van stdin; exitcode 2 houdt foute feedback tegen
"""
import json
import sys

CRITERIA = ("R1", "R2", "R3", "R4")


def controleer(oordeel):
    """Lijst met fouten (leeg = in orde)."""
    fouten = []
    oordelen = oordeel.get("oordelen") if isinstance(oordeel, dict) else None
    if not isinstance(oordelen, list):
        return ["geen lijst 'oordelen'"]
    # TODO 1: controleer en voeg een tekst aan 'fouten' toe als:
    #   - een criterium uit CRITERIA niet precies één keer voorkomt;
    #   - een oordeel niet "voldoet" of "voldoet niet" is;
    #   - een criterium "voldoet niet" heeft maar geen punten;
    #   - een punt geen "sectie" of geen "bewijs" heeft (leeg telt als ontbrekend).
    return fouten


if __name__ == "__main__":
    if "--hook" in sys.argv:
        invoer = json.load(sys.stdin)
        pad = invoer.get("tool_input", {}).get("file_path", "")
        if not pad.endswith(".json") or "feedback" not in pad:
            sys.exit(0)                                            # niet onze zaak
        try:
            fouten = controleer(json.load(open(pad, encoding="utf-8")))
        except ValueError as e:
            fouten = [f"geen geldige JSON: {e}"]
        if fouten:
            print("Feedback afgekeurd door de hook: " + "; ".join(fouten), file=sys.stderr)
            sys.exit(2)                                            # exitcode 2: Claude Code krijgt de melding terug
        sys.exit(0)
    fouten = controleer(json.load(open(sys.argv[1], encoding="utf-8")))
    print("in orde" if not fouten else "\n".join(fouten))
    sys.exit(1 if fouten else 0)
