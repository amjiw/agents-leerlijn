"""controleer.py - werkt stap O5? Controleert mijn_geheugen.py (of met --uitwerking de uitwerking) en de agent.

  python controleer.py
  python controleer.py --uitwerking
"""
import copy
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o5_")
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern")]
import controle as C  # noqa: E402

C.kop("O5", "uitwerking/geheugen.py" if C.UITW else "mijn_geheugen.py")
A = C.agent_module(HIER)
G, AM, RV = A.G, A.AM, A.RV
p = AM.standaard_as()
q = copy.deepcopy(p)
q["segmenten"][5]["diameter_mm"] = 28
q["segmenten"][3]["lengte_mm"] = 180
v = G.verschil(p, q)
C.check("koppelingstap: Ø25 → Ø28" in v and "tussenstuk: lengte 190 → 180" in v, f"verschil: {v}",
        "vergelijk per segmentnaam diameter_mm en lengte_mm (TODO 1)")
C.check(G.verschil(p, p) == [], "geen verschil bij hetzelfde ontwerp", "geef een lege lijst als niets verandert")
r = copy.deepcopy(p)
r["spiebanen"][0]["lengte_mm"] = 30
C.check("spiebanen gewijzigd" in G.verschil(p, r), "een gewijzigde spiebaan wordt gemeld", "vergelijk ook de spiebanen")

try:
    a = G.nieuwe_revisie(p, "proef A")
    b = G.nieuwe_revisie(q, "proef B")
    C.check(a["revisie"] == "A" and b["revisie"] == "B" and "koppelingstap: Ø25 → Ø28" in b["verschil"],
            f"nieuwe_revisie geeft A en daarna B met het verschil", "volgende letter = ascii_uppercase[len(bestaand)] (TODO 2)")
    C.check((RV.map_() / "A.json").exists() and (RV.map_() / "B.json").exists(), "de revisies staan als bestand in de ontwerpmap",
            "schrijf de revisie naar RV.map_() / f'{letter}.json'")
    oud_lijst = RV.lijst
    RV.lijst = lambda: oud_lijst()[:1]          # alsof de lijst alleen A kent, terwijl B.json al bestaat
    voor = (RV.map_() / "B.json").read_text(encoding="utf-8")
    try:
        G.nieuwe_revisie(p, "zou B overschrijven")
        geweigerd = False
    except FileExistsError:
        geweigerd = True
    RV.lijst = oud_lijst
    C.check(geweigerd and (RV.map_() / "B.json").read_text(encoding="utf-8") == voor,
            "een bestaande revisie wordt nooit overschreven", "raise FileExistsError als het bestand al bestaat")
except NotImplementedError as e:
    C.check(False, "nieuwe_revisie", str(e))
import shutil  # noqa: E402
shutil.rmtree(RV.map_())

antwoord, _, logboek = A.agent("nep", toon=False)
namen = [n for n, _, _ in logboek]
C.check(namen[0] == "lees_geheugen" and "leg_revisie_vast" in namen and "revisie B" in antwoord,
        f"de agent verwerkte WV-01: {antwoord[:80]}", "kijk welke tool een fout gaf")
C.check(AM.opdracht()["vermogen_kW"] == 1.5 and AM.opdracht(origineel=True)["vermogen_kW"] == 1.1,
        "de actuele opdracht heeft 1,5 kW; het origineel is ongewijzigd", "pas_opdracht_aan schrijft opdracht_actueel.json")
pad = A.schrijf_tcd()
tekst = pad.read_text(encoding="utf-8") if pad else ""
C.check("5. Revisies" in tekst and "WV-01" in tekst and "25,9 mm" in tekst, "het TCD heeft hoofdstuk 5 en de nieuwe berekening (d_min 25,9 mm)",
        "schrijf_tcd leest de revisies")
antwoord, _, _ = A.agent("nep", toon=False)
C.check("geen open wijzigingsverzoeken" in antwoord and len(RV.lijst()) == 2,
        "de volgende dag weet de agent uit zijn geheugen dat er niets meer te doen is", "lees_geheugen meldt de open verzoeken")
C.einde("O5", "je agent werkt verder vanuit de ontwerpmap, verwerkt een wijziging en legt een nieuwe revisie vast.")
