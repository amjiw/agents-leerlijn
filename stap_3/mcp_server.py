"""mcp_server.py - stap 3: dezelfde tools als MCP-server, zodat ook Claude Code, de Claude-desktopapp of een andere
MCP-client ze kan gebruiken. Er staat geen rekenwerk in dit bestand: het meldt alleen de functies uit
mijn_tools.py (of met --uitwerking uitwerking/tools.py) aan.

Starten doet de MCP-client zelf (via stdio). Aanmelden bij Claude Code, vanuit de map stap_3:
  claude mcp add tcd-tools -- python mcp_server.py
Daarna in Claude Code: "Lees sectie 4 van het TCD en controleer de vloeigrens met de materiaaltool."
"""
import logging
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
if "--uitwerking" in sys.argv:
    from uitwerking import tools
else:
    import mijn_tools as tools

try:                                                   # MCP Python SDK 2.x
    from mcp.server.mcpserver import MCPServer as Server
except ImportError:                                    # MCP Python SDK 1.x
    from mcp.server.fastmcp import FastMCP as Server

# loggen naar een bestand, NOOIT naar het scherm: stdout is het kanaal tussen client en server
logging.basicConfig(filename=HIER / "mcp_server.log", level=logging.INFO, format="%(asctime)s %(message)s")

server = Server(name="tcd-tools", instructions=(
    "Tools om de berekeningen in een TCD na te rekenen. Gebruik altijd deze tools voor getallen en "
    "materiaalwaarden; reken niet zelf. Eenheden staan in de parameternamen."))

for f in tools.TOOLS.values():
    server.tool()(f)                                   # de docstring wordt de beschrijving voor het model

if __name__ == "__main__":
    logging.info("start, tools: %s", list(tools.TOOLS))
    server.run()
