"""vrijgeven.py - stap O9: een MENS geeft het ontwerp vrij. De agent heeft geen tool hiervoor.

  python vrijgeven.py --naam "Naam docent" --akkoord

Eerst draaien alle controles op het ontwerp in de ontwerpmap: eisen E1-E6, sterkte (doorsnede om de 2,5 mm),
stijfheid, maatcontrole en tekencontrole. Slaagt er één niet, dan wordt er niets vrijgegeven. Bij vrijgave krijgt de
tekening een groen stempel met naam en datum, en hoofdstuk 9 van het TCD wordt bijgewerkt.
"""
import datetime
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "kern"))
import asmodel as AM  # noqa: E402
import eisen as EI  # noqa: E402
import rekenen as RK  # noqa: E402
import revisies as RV  # noqa: E402
import tcd as TCD  # noqa: E402
import tekencontrole as TC  # noqa: E402


def controles():
    m = AM.ontwerpmap()
    f = m / "ontwerp.json"
    if not f.exists():
        return None, "geen ontwerp in de ontwerpmap (maak eerst een ontwerp, stap O3)", None
    p = json.loads(f.read_text(encoding="utf-8"))
    opd = AM.opdracht()
    r = RK.uit_opdracht(opd, AM.materialen())
    uit, fout = [], []
    e = EI.controleer(p, opd, r["d_min_mm"])
    (uit if all(x["ok"] for x in e) else fout).append("eisen E1-E6 " + ("voldoen" if all(x["ok"] for x in e) else
                                                       "voldoen niet: " + ", ".join(x["id"] for x in e if not x["ok"])))
    # sterkte en stijfheid met dezelfde controle als de optimalisatie (stap O8), voor dit ontwerp
    pos = AM.lagerposities(p)
    if len(pos["lagers_x_mm"]) == 2 and pos["kettingwiel_x_mm"] is not None:
        import math
        import balk as BK
        xA, xB = pos["lagers_x_mm"]
        toel = AM.materialen()[opd["materiaal"]]["vloeigrens_MPa"] / opd["veiligheid"]
        sv = 0.0
        x = 1.25
        while x < AM.lengte(p):
            ds = AM.doorsnede(p, x)
            mo = RK.momenten_op(x, xA, xB, pos["kettingwiel_x_mm"], r["F_N"], r["T_Nm"], AM.lengte(p))
            sv = max(sv, math.sqrt((mo["Mb_Nm"] * 1000 / ds["W_b_mm3"]) ** 2 + 3 * (mo["T_Nm"] * 1000 / ds["W_t_mm3"]) ** 2))
            x += 2.5
        (uit if sv <= toel else fout).append(f"sterkte: von Mises max {sv:.0f} MPa (toelaatbaar {toel:.0f})")
        d = BK.doorbuiging(p, r["F_N"], xA, xB, pos["kettingwiel_x_mm"])
        th = max(abs(t) for t in d["theta_lagers_rad"])
        ok = abs(d["v_onder_kracht_mm"]) <= 0.1 and th <= 0.001
        (uit if ok else fout).append(f"stijfheid: doorbuiging {abs(d['v_onder_kracht_mm']):.3f} mm, hoek {th:.5f} rad")
    b = TCD.bewaar_ontwerp(p, r["d_min_mm"])
    (uit if all(x["ok"] for x in b["maatcontrole"]) else fout).append(f"maatcontrole {sum(x['ok'] for x in b['maatcontrole'])}/{len(b['maatcontrole'])}")
    t = TC.controleer(m)
    (uit if all(x["ok"] for x in t) else fout).append("tekencontrole T1-T4 " + ("goed" if all(x["ok"] for x in t) else TC.samenvatting(t)))
    return p, uit + fout, fout


def geef_vrij(naam, akkoord=False):
    p, alles, fout = controles()
    if p is None:
        return {"vrijgegeven": False, "reden": alles}
    if fout:
        return {"vrijgegeven": False, "reden": "controles mislukt: " + "; ".join(fout), "controles": alles}
    if not akkoord or not naam.strip():
        return {"vrijgegeven": False, "reden": "geef je naam en --akkoord: vrijgeven is een bewuste handeling", "controles": alles}
    datum = datetime.date.today().isoformat()
    revs = RV.lijst()
    v = {"naam": naam.strip(), "datum": datum, "revisie": revs[-1]["revisie"] if revs else "-", "controles": alles}
    r = RK.uit_opdracht(AM.opdracht(), AM.materialen())
    TCD.bewaar_ontwerp(p, r["d_min_mm"], stempel=f"VRIJGEGEVEN door {naam.strip()} op {datum}")
    (AM.ontwerpmap() / "vrijgave.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"vrijgegeven": True, **v}


if __name__ == "__main__":
    naam = sys.argv[sys.argv.index("--naam") + 1] if "--naam" in sys.argv else ""
    u = geef_vrij(naam, "--akkoord" in sys.argv)
    print(json.dumps(u, ensure_ascii=False, indent=1))
    if u["vrijgegeven"]:
        sys.path.insert(0, str(HIER))
        import agent  # noqa: E402
        print("TCD bijgewerkt (hoofdstuk 9):", agent.schrijf_tcd())
