"""model.py - één functie om een taalmodel iets te vragen, met een keuze aan 'backends'.

Je agent roept alleen  vraag(systeem, tekst, stop)  aan. Welk model antwoordt, bepaal je met één instelling:

  nep                                    nepmodel: gratis, offline, altijd hetzelfde antwoord (standaard)
  nep-gokker                             nepmodel dat de tool overslaat en zelf een getal verzint
  anthropic:claude-opus-5-5              Claude via de API (omgevingsvariabele ANTHROPIC_API_KEY; kost tegoed)
  claudecode                             Claude via je abonnement (Claude Code moet geïnstalleerd en ingelogd zijn)
  openai:llama3.2@http://127.0.0.1:11434/v1
                                         elk OpenAI-compatibel model: lokaal via Ollama, of de AI-dienst van je
                                         hogeschool (sleutel in omgevingsvariabele LLM_API_KEY)

Kies de instelling met  --model ...  op de opdrachtregel, of met de omgevingsvariabele LEERLIJN_MODEL.
Elke aanroep telt tokens en tijd in GEBRUIK, zodat je in stap 2 modellen kunt vergelijken.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

GEBRUIK = {"aanroepen": 0, "tokens_in": 0, "tokens_uit": 0, "seconden": 0.0}


def kies_model(argv=None):
    """Lees '--model X' uit de opdrachtregel; anders LEERLIJN_MODEL; anders 'nep'."""
    argv = sys.argv if argv is None else argv
    if "--model" in argv:
        return argv[argv.index("--model") + 1]
    return os.environ.get("LEERLIJN_MODEL", "nep")


def vraag(systeem, tekst, stop=None, model=None):
    """Stuur de systeemprompt en de tekst naar het gekozen model en geef het antwoord (tekst) terug.
    'stop' is een lijst stopwoorden: het model houdt op vóór het eerste stopwoord."""
    model = model or kies_model()
    t0 = time.time()
    if model.startswith("nep"):
        import nepmodel
        antwoord, t_in, t_uit = nepmodel.antwoord(model, systeem, tekst), len(tekst) // 4, 0
        t_uit = len(antwoord) // 4
    elif model.startswith("anthropic:"):
        antwoord, t_in, t_uit = _anthropic(model.split(":", 1)[1], systeem, tekst, stop)
    elif model == "claudecode":
        antwoord, t_in, t_uit = _claudecode(systeem, tekst)
    elif model.startswith("openai:"):
        naam, _, url = model.split(":", 1)[1].partition("@")
        antwoord, t_in, t_uit = _openai(naam, url or "http://127.0.0.1:11434/v1", systeem, tekst, stop)
    else:
        raise SystemExit(f"onbekend model '{model}'. Kies nep, anthropic:<naam>, claudecode of openai:<naam>@<url>")
    # sommige backends kennen geen stopwoorden: dan knippen we zelf af
    for s in stop or []:
        if s in antwoord:
            antwoord = antwoord[:antwoord.index(s)]
    GEBRUIK["aanroepen"] += 1
    GEBRUIK["tokens_in"] += t_in
    GEBRUIK["tokens_uit"] += t_uit
    GEBRUIK["seconden"] += time.time() - t0
    return antwoord


def _anthropic(naam, systeem, tekst, stop):
    import anthropic                                   # pip install anthropic
    r = anthropic.Anthropic().messages.create(
        model=naam, max_tokens=1500, system=systeem,
        messages=[{"role": "user", "content": tekst}], stop_sequences=stop or [])
    return "".join(b.text for b in r.content if b.type == "text"), r.usage.input_tokens, r.usage.output_tokens


def _claudecode(systeem, tekst):
    """Claude Code zonder tools, alleen als tekstmodel (via het abonnement; geen API-sleutel doorgeven)."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    r = subprocess.run(["claude", "-p", "--system-prompt", systeem, "--tools", "", "--output-format", "json"],
                       input=tekst, capture_output=True, text=True, encoding="utf-8", env=env, timeout=600)
    if r.returncode != 0:
        raise SystemExit("claudecode mislukte: " + (r.stderr or r.stdout)[:300])
    d = json.loads(r.stdout)
    u = d.get("usage", {})
    t_in = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
    return d.get("result", ""), t_in, u.get("output_tokens", 0)


def _openai(naam, url, systeem, tekst, stop):
    """OpenAI-compatibele chat-API (Ollama, vLLM, AI-dienst van de hogeschool) met alleen de standaardbibliotheek."""
    body = {"model": naam, "messages": [{"role": "system", "content": systeem}, {"role": "user", "content": tekst}],
            "temperature": 0}
    if stop:
        body["stop"] = stop
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "geen")})
    with urllib.request.urlopen(req, timeout=600) as f:
        d = json.load(f)
    u = d.get("usage", {})
    return d["choices"][0]["message"]["content"], u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
