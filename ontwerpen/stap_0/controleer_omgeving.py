"""controleer_omgeving.py - stap O0: staat alles klaar voor het ontwerpspoor?

  python controleer_omgeving.py
"""
import importlib.util
import json
import sys
import threading
import urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
ONTWERPEN = HIER.parent
sys.path[:0] = [str(ONTWERPEN / "kern"), str(ONTWERPEN.parent / "gedeeld")]
fouten = 0


def meld(ok, tekst, hulp=""):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok or not hulp else f"\n        -> {hulp}"))
    fouten += not ok


print("Stap O0: controle van je omgeving (ontwerpspoor)")
meld(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]} (3.10 of nieuwer nodig)",
     "installeer Python 3.12 via python.org en vink 'Add python.exe to PATH' aan")
for f in ["kern/asmodel.py", "kern/tekening.py", "kern/tcd.py", "kern/opdracht.json", "kern/viewer.js",
          "kern/vendor/three.r128.min.js", "kern/vendor/OrbitControls.r128.js", "stap_0/live.html"]:
    meld((ONTWERPEN / f).exists(), f"bestand ontwerpen/{f}", "pak de zip opnieuw uit; laat de mappenstructuur intact")
meld((ONTWERPEN.parent / "gedeeld" / "model.py").exists(), "bestand gedeeld/model.py (gedeeld met het spoor Beoordelen)",
     "pak de hele map agents-leerlijn uit, niet alleen de map ontwerpen")

try:
    import asmodel as AM
    import eisen as EI
    import tekening as TK
    p = AM.standaard_as()
    nt = AM.net(p)
    svg, maten = TK.teken(p, "proef")
    meld(not AM.fouten(p) and len(nt["indices"]) > 1000 and svg.startswith("<svg"), "as, 3D-net en tekening maken")
    meld(all(r["ok"] for r in TK.maatcontrole(p, maten, nt)), "maatcontrole van de tekening")
    meld(all(e["ok"] for e in EI.controleer(p, None, 23.4)), "eisencontrole van het voorbeeldontwerp")
except Exception as e:  # noqa: BLE001
    meld(False, f"as, 3D-net en tekening maken ({type(e).__name__}: {e})")

try:                                                      # de live-server op een vrije poort, zonder browser
    import live_as  # noqa: E402
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), live_as.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    start = json.loads(urllib.request.urlopen(url + "/start", timeout=10).read())
    req = urllib.request.Request(url + "/model", data=json.dumps(start["params"]).encode(), method="POST")
    d = json.loads(urllib.request.urlopen(req, timeout=20).read())
    meld(not d["fouten"] and "svg" in d, "de live-server antwoordt (live_as.py)")
    srv.shutdown()
except Exception as e:  # noqa: BLE001
    meld(False, f"de live-server ({type(e).__name__}: {e})", "start  python live_as.py  en lees de foutmelding")

print("Optioneel:")
for pakket, waarvoor in [("mcp", "stap O3: MCP-server            (pip install mcp)"),
                         ("cadquery", "STEP-export met CadQuery       (pip install cadquery; de eerste import kan minuten duren)"),
                         ("anthropic", "Claude via de API              (pip install anthropic)")]:
    print(("  OK    " if importlib.util.find_spec(pakket) else "  --    ") + waarvoor)

print("\nStap O0 werkt: start  python live_as.py  en schuif aan je as." if not fouten
      else f"\n{fouten} probleem/problemen: los ze eerst op.")
sys.exit(1 if fouten else 0)
