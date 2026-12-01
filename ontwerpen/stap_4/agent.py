"""agent.py - stap O4: de ontwerpagent kiest lager, spieën en materiaal met de kennisbank, elk met bron. Daarna vult
deze code hoofdstuk 4 van het TCD uit het logboek van de tools.

  python agent.py                      met jouw mijn_kennis.py en het nepmodel
  python agent.py --uitwerking         met de uitwerking
  python agent.py --model nep-gokker   een agent die de kennisbank overslaat en de levensduureis gokt
  python agent.py --model claudecode   met een echt model
"""
import html
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parents[1] / "gedeeld"), str(HIER.parent / "kern"), str(HIER)]
import agentbasis as AB  # noqa: E402
import asmodel as AM  # noqa: E402
import model  # noqa: E402
import ontwerptools as OT  # noqa: E402
import tcd as TCD  # noqa: E402

if "--uitwerking" in sys.argv:
    from uitwerking import kennis_tools as KT  # noqa: E402
else:
    import mijn_kennis as KT  # noqa: E402

TOOLS = {"lees_opdracht": OT.lees_opdracht, "minimale_asdiameter": OT.minimale_asdiameter, **KT.TOOLS}
SYSTEEM = AB.systeem(
    "Je bent een ontwerpagent voor werktuigbouwkundige constructies. Kies voor de aandrijfas uit de opdracht het "
    "lager (met de lagerreactie uit de sterkteberekening), de spieën voor kettingwiel en koppeling, en controleer het "
    "materiaal. Zoek eisen, zoals de vereiste levensduur, op in de kennisbank. Noem bij elke keuze de bron.", TOOLS)
VRAAG = "Kies lager, spieën en materiaal voor de aandrijfas van de rollenbaan, met bron en toetsing."


def agent(model_naam=None, toon=True):
    for k in OT.STAAT:
        OT.STAAT[k] = None
    return AB.draai(SYSTEEM, VRAAG, TOOLS, model_naam=model_naam, toon=toon)


def eis_uit_kennis(logboek, eis):
    """Kwam de gebruikte levensduureis uit een passage die de agent heeft opgezocht? Geeft de bron of None."""
    te_vinden = f"{eis:,.0f}".replace(",", " ")
    for naam, _, u in logboek:
        if naam == "zoek_kennis" and isinstance(u, dict):
            for p in u.get("passages", []):
                if te_vinden in p["tekst"]:
                    return p["bron"]
    return None


def sectie(logboek):
    lager = AB.laatste(logboek, "kies_lager", "lager")
    if not lager:
        return None
    opd = AM.opdracht()
    bron_eis = eis_uit_kennis(logboek, lager["eis_h"])
    rijen = [("Lager", f"{lager['lager']} (D {lager['D_mm']} mm, B {lager['B_mm']} mm, C {TCD.nl(lager['C_kN'])} kN)",
              f"L10h = {TCD.nl(lager['L10h'], 0)} h ≥ {TCD.nl(lager['eis_h'], 0)} h; getoetst: "
              + ", ".join(f"{g['type']} {TCD.nl(g['L10h'], 0)} h" for g in lager["getoetst"]),
              html.escape(lager["bron"]))]
    rijen.append(("Levensduureis", f"{TCD.nl(lager['eis_h'], 0)} h",
                  "uit de kennisbank" if bron_eis else "<b class='rood'>niet in de kennisbank gevonden: eis gegokt?</b>",
                  html.escape(bron_eis or "—")))
    for naam, args, u in logboek:
        if naam == "kies_spie" and isinstance(u, dict) and "fout" not in u:
            comp = next((c for c in opd["componenten"] if c.get("boring_mm") == u["d_mm"] and "spie" in c), None)
            klopt = ""
            if comp:
                ok = comp["spie"]["breedte_mm"] == u["b_mm"] and comp["spie"]["diepte_mm"] == u["t1_mm"]
                klopt = f"{comp['naam']}: " + ("gelijk aan de opdracht" if ok else "<b class='rood'>wijkt af van de opdracht</b>")
            rijen.append((f"Spie Ø{TCD.nl(u['d_mm'], 0)}", f"{u['b_mm']} × {u['h_mm']}, t1 = {TCD.nl(u['t1_mm'])} mm", klopt,
                          html.escape(u["bron"])))
    mat = AB.laatste(logboek, "materiaal", "vloeigrens_MPa")
    if mat:
        rijen.append(("Materiaal", f"{mat['naam']} ({html.escape(mat['soort'])})",
                      f"Re = {mat['vloeigrens_MPa']} MPa, Rm = {mat['treksterkte_MPa']} MPa", html.escape(mat["bron"])))
    return TCD.tabel(["Keuze", "Waarde", "Toetsing", "Bron"], rijen) + (
        "<p class='klein'>Elke waarde komt uit een tool die de kennisbank leest (ontwerpen/kern/kennis/). "
        "De agent koos; de code toetste en noteerde de bron.</p>")


def schrijf_tcd(logboek):
    s = sectie(logboek)
    if not s:
        print("Geen lagerkeuze: het TCD is niet bijgewerkt.")
        return None
    TCD.schrijf_sectie("4", s, "O4", ai=True)
    return TCD.bouw()


if __name__ == "__main__":
    antwoord, _, logboek = agent(model.kies_model())
    print("\nAntwoord:", antwoord)
    print("Toolaanroepen:", [n for n, _, _ in logboek], "| gebruik:", model.GEBRUIK)
    pad = schrijf_tcd(logboek)
    if pad:
        print("TCD bijgewerkt (hoofdstuk 4):", pad)
