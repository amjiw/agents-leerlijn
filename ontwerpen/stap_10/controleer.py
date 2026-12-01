"""controleer.py - werkt stap O10? Controleert mijn_praktijk.py (of met --uitwerking de uitwerking) en de hele keten.

  python controleer.py
  python controleer.py --uitwerking
"""
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o10_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import controle as C  # noqa: E402

C.kop("O10", "uitwerking/praktijk.py" if C.UITW else "mijn_praktijk.py")
P = C.laad("praktijk", HIER / ("uitwerking/praktijk.py" if C.UITW else "mijn_praktijk.py"))
a, b, c = P.maak_variant(2027, 3), P.maak_variant(2027, 3), P.maak_variant(2027, 4)
C.check(a == b, "dezelfde seed en hetzelfde studentnummer geven dezelfde opdracht", "gebruik alleen rnd (random.Random met de seed) (TODO 1)")
C.check(a.get("naam") == "Aandrijfas rollenbaan RB-03" and a.get("tekeningnr") == "RB-03-001" and a.get("student") == 3,
        f"naam en tekeningnummer per student: {a.get('naam')}, {a.get('tekeningnr')}", "f'Aandrijfas rollenbaan RB-{nr:02d}' en f'RB-{nr:02d}-001'")
C.check(all(a.get(k) in v for k, v in P.KEUZES.items()), "alle getallen komen uit KEUZES", "kies met rnd.choice uit KEUZES")
verschillend = len({tuple(P.maak_variant(2027, n)[k] for k in P.KEUZES) for n in range(1, 9)})
C.check(verschillend >= 6, f"acht studenten krijgen {verschillend} verschillende opdrachten", "elke student een eigen combinatie")
r = P.nakijkregel(P.AM.opdracht(origineel=True))
C.check(r.get("haalbaar") and r.get("massa_kg") == 2.295 and r.get("lager") == "6205" and r.get("d_min_mm") == 23.4,
        f"nakijkregel van de basisopdracht: {r}", "d_min uit RK.uit_opdracht, optimum uit OR.optimum (TODO 2)")
riem = {**P.AM.opdracht(origineel=True), "belastinggeval": "riemschijf"}
C.check(P.nakijkregel(riem).get("haalbaar") is False, "een opdracht zonder haalbaar ontwerp wordt herkend", "haalbaar = uitkomst is niet None")
lijst = P.varianten(2027, 2)
C.check(len(lijst) == 2 and all(rg["haalbaar"] for _, rg in lijst), "varianten() levert alleen haalbare opdrachten", "die functie staat er al")

import ontwerp_tcd as O  # noqa: E402
u = O.keten(P.AM.opdracht(origineel=True), "nep")
tekst = Path(u.get("tcd", "")).read_text(encoding="utf-8") if u.get("tcd") else ""
gevuld = sum(f"{n}. " in tekst for n in range(1, 11))
C.check(u["status"] == "klaar voor vrijgave door een mens" and u["massa_kg"] == u["optimum_kg"],
        f"de keten: {u['status']}, {u['massa_kg']} kg (optimum {u['optimum_kg']} kg)", "zie ontwerp_tcd.keten()")
C.check("nog leeg (stap O9)" in tekst and "10. Verantwoording en kosten" in tekst and "Gedaan door" in tekst,
        "het TCD is compleet tot op de vrijgave (hoofdstuk 9 blijft voor een mens), met verantwoording", "keten() schrijft 1-8 en 10")
C.einde("O10", "één opdracht wordt een volledig TCD, en elke student krijgt een eigen opdracht met nakijkmodel.")
