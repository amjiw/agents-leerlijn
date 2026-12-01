"""mijn_kennis.py - stap 4: jouw kennisbank. Vul TODO 1 en 2 in; draai daarna  python controleer.py

Documenten worden in passages geknipt (per kopje), elke passage krijgt metadata (bron, kop), en zoeken gaat op
gedeelde woorden. Geen embeddings nodig: voor een handvol documenten is dit transparant en goed genoeg.
"""
import re
from pathlib import Path

KENNIS = Path(__file__).resolve().parents[1] / "materiaal" / "kennis"
STOP = set("de het een en van in op met voor is zijn dat die dit aan als bij of te om door naar wat wordt niet ook "
           "je jij er dan tot uit over per elke elk geen".split())


def knip(pad):
    """Een markdown-document -> passages per '## '-kopje, met metadata (bron = bestandsnaam, kop = het kopje)."""
    tekst = Path(pad).read_text(encoding="utf-8")
    passages = []
    for deel in re.split(r"^## ", tekst, flags=re.M)[1:]:
        kop, _, inhoud = deel.partition("\n")
        passages.append({"bron": Path(pad).stem, "kop": kop.strip(), "tekst": " ".join(inhoud.split())})
    return passages


def alle_passages():
    return [p for f in sorted(KENNIS.glob("*.md")) for p in knip(f)]


def woorden(t):
    """De betekenisvolle woorden van een tekst: kleine letters, langer dan 2 tekens, geen stopwoorden."""
    return {w for w in re.findall(r"[a-zà-ÿ0-9_]+", t.lower()) if len(w) > 2 and w not in STOP}


def score(vraag, passage):
    """Hoe goed past de passage bij de vraag?"""
    # TODO 1: tel hoeveel woorden(vraag) ook in woorden(passage["tekst"]) staan, plus 2 x het aantal dat in
    #         woorden(passage["kop"]) staat (een treffer in het kopje zegt meer). Tip: verzamelingen, & en len().
    return 0


def zoek(vraag, bron=None, k=3):
    """De k best passende passages met een score > 0. Met bron='rubric' alleen passages uit rubric.md."""
    # TODO 2: filter alle_passages() op bron (als die is opgegeven), sorteer op score (hoogste eerst) en geef de
    #         beste k terug, zonder passages met score 0.
    return []
