"""controleer.py - werkt stap O3? Controleert mijn_tools.py (of met --uitwerking de uitwerking), de ontwerpagent en
de MCP-server.

  python controleer.py
  python controleer.py --uitwerking
"""
import asyncio
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
UITW = "--uitwerking" in sys.argv
os.environ["ONTWERPMAP"] = tempfile.mkdtemp(prefix="o3_")        # de controle raakt jouw ontwerpmap niet aan
fouten = 0


def check(ok, tekst, hulp):
    global fouten
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok else f"\n        -> {hulp}"))
    fouten += not ok


def laad(naam, pad):
    spec = importlib.util.spec_from_file_location(naam, pad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


print("Stap O3: controle van " + ("uitwerking/tools.py" if UITW else "mijn_tools.py"))
sys.argv = [sys.argv[0]] + (["--uitwerking"] if UITW else [])
A = laad("agent_o3", HIER / "agent.py")                         # laadt ook jouw tools (of de uitwerking)
T = A.tools
import asmodel as AM  # noqa: E402

check("fout" in T.doorsnede(62.5), "doorsnede zonder ontwerp geeft een foutmelding", "die controle staat al in de tool")
p = AM.standaard_as()
T.minimale_asdiameter(1.1, 40, 150, 50, 275, 430, 2)
T.maak_as(**p)
d = T.doorsnede(62.5)
check(abs(d.get("sigma_b_MPa", 0) - 40.2) < 0.15 and abs(d.get("tau_MPa", 0) - 33.8) < 0.15,
      f"doorsnede(62.5): sigma_b = {d.get('sigma_b_MPa')}, tau = {d.get('tau_MPa')} MPa (verwacht 40.2 en 33.8)",
      "sigma_b = Mb * 1000 / W_b en tau = T * 1000 / W_t (TODO 1); vergeet de factor 1000 niet")
check(abs(d.get("sigma_v_MPa", 0) - 71.0) < 0.15 and d.get("voldoet") is True,
      f"von Mises {d.get('sigma_v_MPa')} MPa, toelaatbaar {d.get('toelaatbaar_MPa')} MPa, voldoet = {d.get('voldoet')}",
      "sigma_v = sqrt(sigma_b**2 + 3 * tau**2), toelaatbaar = Re / veiligheid, voldoet = sigma_v <= toelaatbaar")
d2 = T.doorsnede(200)
check(d2.get("spiebaan") is False and d2.get("T_Nm", 0) > 0 and d2.get("sigma_v_MPa", 0) > 0,
      f"doorsnede(200) in het tussenstuk: geen spiebaan, sigma_v = {d2.get('sigma_v_MPa')} MPa",
      "geef ook buiten de spiebaan de spanningen terug")

t = T.maak_tekening()
check(t.get("maten_gecontroleerd") == 13 and (Path(os.environ["ONTWERPMAP"]) / "tekening.svg").exists(),
      f"maak_tekening: {t}", "laat TCD.bewaar_ontwerp de bestanden schrijven en tel de regels van de maatcontrole (TODO 2)")
oud = T.TCD.bewaar_ontwerp
T.TCD.bewaar_ontwerp = lambda q, dm=None: {**oud(q, dm), "maatcontrole": [{"maat": "Ø segment 2", "tekening": 35, "gemeten": 34.0, "ok": False}]}
t = T.maak_tekening()
T.TCD.bewaar_ontwerp = oud
check("fout" in t and "Ø segment 2" in t.get("fout", ""), "een maat die niet klopt, keurt de tekening af",
      "geef {'fout': ...} met de maat die niet klopt als er een regel met ok == False is")

# de ontwerpagent met het nepmodel, en met een nepmodel dat eerst een fout ontwerp maakt
antwoord, _, aanroepen = A.agent(model_naam="nep", toon=False)
namen = [a["tool"] for a in aanroepen]
check(namen == ["lees_opdracht", "minimale_asdiameter", "maak_as", "controleer_eisen", "doorsnede", "maak_tekening"],
      f"de agent riep {len(namen)} tools aan in de verwachte volgorde", f"kreeg {namen}; kijk welke tool een fout gaf")
check("6 van 6" in antwoord and "71,0" in antwoord, f"eindantwoord: {antwoord[:90]!r}...", "het antwoord neemt de getallen uit jouw tools over")
pad = A.schrijf_tcd()
tekst = pad.read_text(encoding="utf-8") if pad else ""
check(all(k in tekst for k in ("1. Opdracht en eisen", "2. Belastingen", "3. 3D-model", "<svg", "concept, gemaakt met een AI-agent")),
      "het TCD heeft hoofdstuk 1 t/m 3 met tekening en AI-label", "schrijf_tcd gebruikt de STAAT van de tools")
antwoord, _, aanroepen = A.agent(model_naam="nep-slordig", toon=False)
namen = [a["tool"] for a in aanroepen]
check(namen.count("maak_as") == 2 and "6 van 6" in antwoord, "een fout eerste ontwerp wordt na controleer_eisen verbeterd",
      "de agent moet de uitkomst van controleer_eisen kunnen lezen; die tool hoort al te werken")


async def mcp_test():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    p = StdioServerParameters(command=sys.executable, args=[str(HIER / "mcp_server.py")] + (["--uitwerking"] if UITW else []),
                              env={**os.environ})
    async with stdio_client(p) as (lees, schrijf):
        async with ClientSession(lees, schrijf) as s:
            await s.initialize()
            namen = sorted(t.name for t in (await s.list_tools()).tools)
            r = await s.call_tool("lees_opdracht", {})
            return namen, " ".join(getattr(c, "text", "") for c in r.content)

try:
    namen, tekst = asyncio.run(asyncio.wait_for(mcp_test(), 60))
    check(namen == sorted(T.TOOLS), f"MCP-server biedt {len(namen)} tools: {', '.join(namen)}", "mcp_server.py meldt elke tool aan")
    check("rollenbaan" in tekst, "MCP-aanroep lees_opdracht geeft de opdracht", "start  python mcp_server.py  los en lees de foutmelding")
except ImportError:
    check(False, "MCP-server", "installeer de MCP-bibliotheek: pip install mcp")
except Exception as e:  # noqa: BLE001
    check(False, f"MCP-server ({type(e).__name__}: {str(e)[:150]})", "start  python mcp_server.py  los en lees de foutmelding")

print("\nStap O3 werkt: je agent ontwerpt de as, toetst de eisen en de spanning, tekent hem en vult het TCD." if not fouten
      else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
