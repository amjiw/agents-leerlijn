"""controleer.py - werkt stap 3? Controleert mijn_tools.py (of met --uitwerking de uitwerking), de agent op het
hele TCD en de MCP-server.

  python controleer.py
  python controleer.py --uitwerking
"""
import asyncio
import importlib.util
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
UITW = "--uitwerking" in sys.argv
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


print("Stap 3: controle van " + ("uitwerking/tools.py" if UITW else "mijn_tools.py"))
T = laad("tools_onder_test", HIER / ("uitwerking/tools.py" if UITW else "mijn_tools.py"))
r = T.afschuiving_pen(10000, 10, 2)
check(abs(r.get("spanning_MPa", 0) - 63.7) < 0.05, f"afschuiving_pen(10000, 10, 2) = {r}", "verwacht 63.7 MPa (TODO 1)")
check(abs(T.afschuiving_pen(10000, 10, 1).get("spanning_MPa", 0) - 127.3) < 0.05, "enkelsnedig geeft 127.3 MPa",
      "bij sneden = 1 telt het oppervlak één keer")
check("fout" in T.afschuiving_pen(10000, 10, 3), "sneden = 3 geeft een foutmelding", "alleen 1 of 2 sneden")
r = T.materiaal("s235jr")
check(r.get("vloeigrens_MPa") == 235, f"materiaal('s235jr') geeft vloeigrens {r.get('vloeigrens_MPa')}",
      "zoek zonder op hoofdletters te letten (TODO 2)")
r = T.materiaal("S275")
check("fout" in r and "S235JR" in r.get("fout", ""), "onbekend materiaal geeft een fout met de bekende namen",
      "noem in de foutmelding welke materialen wel bestaan, zodat het model zich kan herstellen")
check("F = 10 kN" in T.lees_tcd("3").get("tekst", ""), "lees_tcd('3') geeft sectie 3", "lees_tcd hoort al te werken")

# de agent op het hele TCD (nepmodel): zes toolaanroepen en feedback met de juiste getallen
sys.argv = [sys.argv[0]] + (["--uitwerking"] if UITW else [])
A = laad("agent_stap3", HIER / "agent.py")
antwoord, transcript, aanroepen = A.agent(A.VRAAG, model_naam="nep", toon=False)
check(len(aanroepen) == 6, f"de agent deed {len(aanroepen)} toolaanroepen (verwacht 6)", "kijk in het transcript welke tool een fout gaf")
for getal, wat in [("88,4", "trekspanning sectie 3"), ("235", "vloeigrens S235JR"), ("63,7", "schuifspanning pen")]:
    check(getal in antwoord, f"feedback noemt {getal} ({wat})", "het nepmodel neemt getallen over uit jouw tools; controleer die tool")
check("afschuiving_pen(F_N: float, d_mm: float, sneden: int = 1)" in A.SYSTEEM, "de systeemprompt bevat de toollijst uit de docstrings",
      "toollijst() bouwt de lijst uit inspect.signature en de docstring")


# de MCP-server: start hem zoals een client dat doet, en vraag de tools op
async def mcp_test():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    p = StdioServerParameters(command=sys.executable, args=[str(HIER / "mcp_server.py")] + (["--uitwerking"] if UITW else []))
    async with stdio_client(p) as (lees, schrijf):
        async with ClientSession(lees, schrijf) as s:
            await s.initialize()
            namen = sorted(t.name for t in (await s.list_tools()).tools)
            r = await s.call_tool("materiaal", {"naam": "C45"})
            return namen, " ".join(getattr(c, "text", "") for c in r.content)

try:
    namen, tekst = asyncio.run(asyncio.wait_for(mcp_test(), 60))
    check(namen == sorted(T.TOOLS), f"MCP-server biedt {len(namen)} tools: {', '.join(namen)}", "mcp_server.py meldt elke tool aan")
    check("430" in tekst, "MCP-aanroep materiaal('C45') geeft vloeigrens 430", "controleer materiaal() (TODO 2)")
except ImportError:
    check(False, "MCP-server", "installeer de MCP-bibliotheek: pip install mcp")
except Exception as e:  # noqa: BLE001
    check(False, f"MCP-server ({type(e).__name__}: {str(e)[:150]})", "start  python mcp_server.py  los en lees de foutmelding")

print("\nStap 3 werkt: je agent heeft een gereedschapskist en elke MCP-client kan je tools gebruiken." if not fouten
      else f"\n{fouten} controle(s) mislukt. Los ze op en draai opnieuw.")
sys.exit(1 if fouten else 0)
