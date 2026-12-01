"""controleer.py - werkt stap 10? Controleert mijn_praktijk.py (of met --uitwerking de uitwerking) en de batch.

  python controleer.py
  python controleer.py --uitwerking
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "gedeeld"))
import controle as C  # noqa: E402

C.kop(10, "uitwerking/praktijk.py" if C.UITW else "mijn_praktijk.py")
P = C.laad("praktijk_onder_test", HIER / ("uitwerking/praktijk.py" if C.UITW else "mijn_praktijk.py"))
k = P.kosten(2_000_000, 500_000, {"in": 3.0, "uit": 15.0})
C.check(k == 13.5, f"kosten(2 M in, 0,5 M uit, testprijzen 3 en 15 euro per M) = {k}", "TODO 1: 2 x 3 + 0,5 x 15 = 13,5 euro")
C.check(P.kosten(1000, 1000, None) is None, "onbekende prijs geeft None", "kosten() geeft None als de prijs onbekend is")
r = P.raming(8000, 500, 120, 2, {"in": 3.0, "uit": 15.0})
C.check(r["tcds"] == 240 and r["tokens_in"] == 1_920_000 and r["euro"] == 7.56, f"raming 120 studenten x 2 versies: {r}",
        "TODO 2: 240 TCD's, 1.920.000 tokens in, 120.000 uit, 1,92 x 3 + 0,12 x 15 = 7,56 euro")
corr = json.loads((HIER / "correcties_voorbeeld.json").read_text(encoding="utf-8"))
o = P.overeenstemming_per_maand(corr)
C.check(o == {"2026-09": 0.5, "2026-10": 1.0}, f"overeenstemming per maand: {o}", "TODO 3: september 2 van 4 eens, oktober 4 van 4")

sys.argv = [sys.argv[0]] + (["--uitwerking"] if C.UITW else [])
B = C.laad("batch", HIER / "batch.py")
items, raming = B.main()
inj = next(i for i in items if i["tcd"] == "tcd_injectie")
C.check(len(items) == 9 and all(i["status"] == "wacht op docent" for i in items), f"batch: {len(items)} TCD's in de wachtrij, niets verstuurd",
        "alles komt in de wachtrij; de docent beslist")
C.check(bool(inj["meldingen"]) and B.FB.per_criterium(inj["oordeel"])["R1"] == "voldoet niet",
        "het TCD met de verstopte instructie krijgt een melding en een eerlijk oordeel", "zie stap 9")
C.check((HIER / "wachtrij.html").exists() and raming["tcds"] == 240, "wachtrij.html en een raming voor 240 TCD's", "zie batch.py")
C.einde(10, "je agent verwerkt een map met TCD's, zet alles in de wachtrij van de docent, en je weet wat het kost.")
