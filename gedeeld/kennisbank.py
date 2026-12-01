"""kennisbank.py - de kennisbank uit stap 4 (uitwerking), als bouwsteen voor stap 5 en verder. Documenten worden in passages geknipt (per kopje), elke
passage krijgt metadata (bron, kop), en zoeken gaat op gedeelde woorden. Geen embeddings nodig: voor een handvol
documenten is dit transparant en goed genoeg. Embeddings zijn een verdieping.
"""
import re
from pathlib import Path

KENNIS = Path(__file__).resolve().parents[1] / "materiaal" / "kennis"
STOP = set("de het een en van in op met voor is zijn dat die dit aan als bij of te om door naar wat wordt niet ook "
           "je jij er dan tot uit over per elke elk geen".split())


def knip(pad):
    """Een markdown-document -> passages per '## '-kopje, met metadata."""
    tekst = Path(pad).read_text(encoding="utf-8")
    passages = []
    for deel in re.split(r"^## ", tekst, flags=re.M)[1:]:
        kop, _, inhoud = deel.partition("\n")
        passages.append({"bron": Path(pad).stem, "kop": kop.strip(), "tekst": " ".join(inhoud.split())})
    return passages


def alle_passages():
    return [p for f in sorted(KENNIS.glob("*.md")) for p in knip(f)]


def woorden(t):
    return {w for w in re.findall(r"[a-zà-ÿ0-9_]+", t.lower()) if len(w) > 2 and w not in STOP}


def score(vraag, passage):
    """Aantal woorden uit de vraag dat in de passage voorkomt; woorden in het kopje tellen dubbel."""
    v = woorden(vraag)
    return len(v & woorden(passage["tekst"])) + 2 * len(v & woorden(passage["kop"]))


def zoek(vraag, bron=None, k=3):
    """De k best passende passages (score > 0), eventueel alleen uit één bron."""
    kandidaten = [p for p in alle_passages() if not bron or p["bron"] == bron]
    gescoord = sorted(((score(vraag, p), p) for p in kandidaten), key=lambda x: -x[0])
    return [p for s, p in gescoord[:k] if s > 0]
