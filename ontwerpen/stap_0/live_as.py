"""live_as.py - stap O0: de aandrijfas live aanpassen in je browser. Nog geen AI: eerst zien wat de tools doen.

  python live_as.py                 start op http://127.0.0.1:8030 en opent je browser
  python live_as.py --poort 8031    andere poort
  python live_as.py --geen-browser  niet zelf de browser openen

Schuif aan lengtes en diameters: het 3D-model en de werktekening veranderen mee, en de eisen uit de opdracht
worden direct gecontroleerd. 'Opslaan in het TCD' schrijft het ontwerp naar de ontwerpmap (ontwerpen/mijn_ontwerp)
en zet hoofdstuk 3 in het TCD. Stoppen: Ctrl+C in dit venster.
Alleen op 127.0.0.1: niets gaat naar buiten.
"""
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HIER = Path(__file__).resolve().parent
KERN = HIER.parent / "kern"
sys.path.insert(0, str(KERN))
import asmodel as AM  # noqa: E402
import eisen as EI  # noqa: E402
import rekenen as RK  # noqa: E402
import tcd as TCD  # noqa: E402
import tekening as TK  # noqa: E402

OPD = AM.opdracht()
BEREKENING = RK.uit_opdracht(OPD, AM.materialen())
D_MIN = BEREKENING["d_min_mm"]
ROOD, STAAL = (0.85, 0.25, 0.2), (0.70, 0.74, 0.78)


def startontwerp():
    f = TCD.map_() / "ontwerp.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else AM.standaard_as(OPD)


def bereken(p):
    f = AM.fouten(p)
    if f:
        return {"fouten": f}
    kleuren = {i: ROOD for i, s in enumerate(p["segmenten"]) if s["diameter_mm"] < D_MIN}
    svg, _ = TK.teken(p, OPD["naam"], OPD["tekeningnr"], OPD["materiaal"], D_MIN)
    return {"fouten": [], "net": AM.net(p, kleuren=kleuren), "massa": AM.massa(p), "svg": svg,
            "eisen": EI.controleer(p, OPD, D_MIN), "posities": AM.lagerposities(p),
            "afrondingen": TK.afrondingscontrole(p, svg)}


def opslaan(p):
    uit = TCD.bewaar_ontwerp(p, D_MIN)
    if not TCD.lees_sectie("1"):
        TCD.schrijf_sectie("1", TCD.sectie_opdracht(OPD), "O0")
    TCD.schrijf_sectie("3", TCD.sectie_model(p, uit, EI.controleer(p, OPD, D_MIN)), "O0 (met de hand)")
    TCD.bouw()
    return {"ok": True, "massa": uit["massa"]}


def maak_step(p):
    uit = AM.step(p, TCD.map_() / "as.step")
    return uit if isinstance(uit, dict) else {"step": str(uit)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def stuur(self, inhoud, soort="application/json", code=200):
        data = inhoud if isinstance(inhoud, bytes) else (inhoud if isinstance(inhoud, str) else json.dumps(inhoud)).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", soort + ("; charset=utf-8" if "text" in soort or "json" in soort or "javascript" in soort else ""))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        pad = self.path.split("?")[0]
        if pad == "/":
            return self.stuur((HIER / "live.html").read_bytes(), "text/html")
        if pad == "/start":
            return self.stuur({"params": startontwerp(), "d_min": D_MIN, "naam": OPD["naam"], "berekening": BEREKENING,
                               "eis_L": OPD["lagerafstand_mm"], "eis_a": OPD["kettingwiel_a_mm"]})
        if pad == "/tcd":
            f = TCD.map_() / "tcd.html"
            return self.stuur(f.read_bytes() if f.exists() else b"Nog geen TCD: klik eerst op 'Opslaan in het TCD'.", "text/html")
        if pad.startswith("/kern/") and pad.endswith(".js"):
            f = (KERN / pad[len("/kern/"):]).resolve()
            if KERN in f.parents and f.exists():
                return self.stuur(f.read_bytes(), "application/javascript")
        self.stuur({"fout": "niet gevonden"}, code=404)

    def do_POST(self):
        p = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        try:
            if self.path == "/model":
                return self.stuur(bereken(p))
            if self.path == "/opslaan":
                f = AM.fouten(p)
                return self.stuur({"fouten": f} if f else opslaan(p))
            if self.path == "/step":
                return self.stuur(maak_step(p))
        except Exception as e:  # noqa: BLE001
            return self.stuur({"fouten": [f"{type(e).__name__}: {e}"]})
        self.stuur({"fout": "niet gevonden"}, code=404)


def main():
    poort = int(sys.argv[sys.argv.index("--poort") + 1]) if "--poort" in sys.argv else 8030
    server = ThreadingHTTPServer(("127.0.0.1", poort), Handler)
    url = f"http://127.0.0.1:{poort}"
    print(f"Live as draait op {url}  (stoppen: Ctrl+C)")
    if "--geen-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("gestopt")


if __name__ == "__main__":
    main()
