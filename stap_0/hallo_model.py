"""hallo_model.py - stap 0: je eerste vraag aan een taalmodel.

  python hallo_model.py                                   het nepmodel antwoordt (gratis, offline)
  python hallo_model.py --model claudecode                Claude via je abonnement
  python hallo_model.py --model anthropic:claude-opus-5-5 Claude via de API (kost tegoed)
  python hallo_model.py --model openai:llama3.2@http://127.0.0.1:11434/v1   lokaal model via Ollama
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gedeeld"))
import model  # noqa: E402

SYSTEEM = "Je bent een behulpzame assistent voor docenten werktuigbouwkunde. Antwoord in het Nederlands, kort."
VRAAG = "Leg in twee zinnen uit wat een trekspanning is."

antwoord = model.vraag(SYSTEEM, VRAAG)
print("Vraag:   ", VRAAG)
print("Antwoord:", antwoord)
print("Gebruik: ", model.GEBRUIK, "(model:", model.kies_model() + ")")
