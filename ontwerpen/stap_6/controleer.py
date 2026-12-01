"""controleer.py - werkt stap O6? Controleert mijn_fem.py (of met --uitwerking de uitwerking), de agenten en de poort.

  python controleer.py
  python controleer.py --uitwerking
"""
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o6_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import controle as C  # noqa: E402

C.kop("O6", "uitwerking/fem_tools.py" if C.UITW else "mijn_fem.py")
A = C.agent_module(HIER)
FT = A.FT
import balk as BK  # noqa: E402

k = FT.element_stijfheid(2.0e6, 10.0)
ref = BK.element_stijfheid(2.0e6, 10.0)
C.check(all(abs(k[i][j] - ref[i][j]) < 1e-6 for i in range(4) for j in range(4)), f"element_stijfheid(EI=2e6, L=10): eerste rij {k[0]}",
        "k = EI/L**3 maal [[12, 6L, -12, 6L], [6L, 4L², -6L, 2L²], ...] (TODO 1)")
C.check(all(abs(k[i][j] - k[j][i]) < 1e-9 for i in range(4) for j in range(4)), "de matrix is symmetrisch", "kijk naar de tekens van de 6L-termen")
v = FT.vergelijk({"RA_N": 1000, "Mb_Nm": 50}, {"RA_N": 1010, "Mb_Nm": 53})
pct = {x["grootheid"]: x["verschil_pct"] for x in v.get("verschillen", [])}
C.check(pct.get("RA_N") == 1.0 and pct.get("Mb_Nm") == 6.0 and v.get("akkoord") is False,
        f"vergelijk: verschillen {pct}, akkoord {v.get('akkoord')}", "verschil_pct = 100 * |fem - hand| / |hand|; akkoord = alles <= 2 % (TODO 2)")
C.check(FT.vergelijk({"RA_N": 1000}, {"RA_N": 1015})["akkoord"] is True, "1,5 % verschil is akkoord", "tolerantie 0,02 = 2 %")

u = A.orkestreer("nep", "kettingwiel")
f = u.get("fem") or {}
C.check(f.get("vergelijking", {}).get("akkoord") is True and abs(f.get("fem", {}).get("RA_N", 0) - 2865) < 3,
        f"kettingwiel: FEM RA = {f.get('fem', {}).get('RA_N')} N, gelijk aan de handberekening", "je FEM klopt niet: controleer TODO 1")
C.check(u["status"] == "akkoord", f"kettingwiel: poort = {u['status']}", "doorbuiging 0,044 mm en hoek 0,00095 rad halen de grenzen")
pad = A.schrijf_tcd(u)
tekst = pad.read_text(encoding="utf-8") if pad else ""
C.check("6. Belastinggevallen en FEM-controle" in tekst and "Momentenlijn" in tekst, "het TCD heeft hoofdstuk 6 met momentenlijn en doorbuiging",
        "schrijf_tcd gebruikt de uitkomst van orkestreer")
u = A.orkestreer("nep", "riemschijf")
C.check(u["status"].startswith("naar de docent") and bool(u.get("fem")) and not all(s["ok"] for s in u["fem"]["stijfheid"]),
        f"riemschijf: sterk genoeg, maar te slap: poort = {u['status']}", "de verificatie-agent moet S1/S2 uit fem_controle lezen")
u = A.orkestreer("nep-gokker", "riemschijf")
C.check("FEM-uitkomst niet" in u["status"], "een verificatie-agent die blind 'akkoord' zegt, wordt door de poort in code tegengehouden",
        "poort() kijkt ook zelf naar de FEM-uitkomst")
C.einde("O6", "een tweede agent verifieert met FEM, en een poort in code beslist wanneer de docent moet kijken.")
