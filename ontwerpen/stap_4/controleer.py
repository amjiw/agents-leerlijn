"""controleer.py - werkt stap O4? Controleert mijn_kennis.py (of met --uitwerking de uitwerking) en de agent.

  python controleer.py
  python controleer.py --uitwerking
"""
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o4_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import controle as C  # noqa: E402

C.kop("O4", "uitwerking/kennis_tools.py" if C.UITW else "mijn_kennis.py")
A = C.agent_module(HIER)
KT = A.KT
r = KT.kies_lager(30, 2865, 40, 50000)
C.check(r.get("lager") == "6206", f"kies_lager(30, 2865 N, 40 omw/min, 50 000 h) = {r.get('lager', r.get('fout'))}",
        "L10h = (C/P)**3 * 1e6 / (60 * n) met C in newton; neem het eerste (lichtste) lager dat de eis haalt (TODO 1)")
g = {x["type"]: x["L10h"] for x in r.get("getoetst", [])}
C.check(abs(g.get("6006", 0) - 46564) <= 2 and abs(g.get("6206", 0) - 148219) <= 2,
        f"levensduur per kandidaat: {g}", "verwacht 6006: 46 564 h en 6206: 148 219 h (reken C in newton)")
C.check("bron" in r, "de lagerkeuze noemt een bron", "geef 'bron': catalogus['_bron'] mee")
C.check("fout" in KT.kies_lager(32, 2865, 40, 50000), "een boring die niet bestaat geeft een fout", "die controle staat er al")
C.check("fout" in KT.kies_lager(30, 2865, 40, 10 ** 7), "een onhaalbare eis geeft een fout met de getoetste lagers",
        "haalt geen lager de eis, geef dan {'fout': ..., 'getoetst': ...}")
s35, s30, s60 = KT.kies_spie(35), KT.kies_spie(30), KT.kies_spie(60)
C.check(s35.get("b_mm") == 10 and s35.get("t1_mm") == 5.0, f"kies_spie(35) = {s35}", "zoek de regel met d_van < d <= d_tot (TODO 2)")
C.check(s30.get("b_mm") == 8, f"kies_spie(30) = {s30.get('b_mm')} x {s30.get('h_mm')} (de grens hoort bij 22-30)",
        "gebruik d_van < d_mm <= d_tot, niet d_van <= d_mm < d_tot")
C.check("fout" in s60, "kies_spie(60) valt buiten de tabel", "geef een fout als geen regel past")

antwoord, _, logboek = A.agent("nep", toon=False)
namen = [n for n, _, _ in logboek]
C.check("zoek_kennis" in namen and "6206" in antwoord, f"de agent zocht de eis op en koos {('6206' if '6206' in antwoord else antwoord[:60])}",
        "kijk welke tool een fout gaf")
pad = A.schrijf_tcd(logboek)
tekst = pad.read_text(encoding="utf-8") if pad else ""
C.check("4. Lager-, materiaal- en spiekeuze" in tekst and "ontwerpregels.md" in tekst and "gelijk aan de opdracht" in tekst,
        "het TCD heeft hoofdstuk 4 met bronnen en de spieën getoetst aan de opdracht", "schrijf_tcd gebruikt het logboek")
_, _, logboek = A.agent("nep-gokker", toon=False)
s = A.sectie(logboek) or ""
C.check("6006" in s and "eis gegokt" in s, "een agent die de kennisbank overslaat, kiest 6006 en het TCD markeert de eis als gegokt",
        "eis_uit_kennis zoekt de gebruikte eis in de opgezochte passages")
C.einde("O4", "je agent kiest lager en spieën met de kennisbank, en elke keuze in het TCD heeft een bron.")
