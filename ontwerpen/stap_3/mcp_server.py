"""mcp_server.py - stap O3: de ontwerptools als MCP-server, zodat Claude Code, de Claude-desktopapp of een andere
MCP-client er een as mee kan ontwerpen. Er staat geen rekenwerk in dit bestand: het meldt alleen de functies uit
mijn_tools.py (of met --uitwerking uitwerking/tools.py) aan.

Aanmelden bij Claude Code, vanuit de map ontwerpen/stap_3:
  claude mcp add as-ontwerp -- python mcp_server.py
Daarna in Claude Code bijvoorbeeld:
  "Lees de opdracht, ontwerp de as en maak de tekening. Maak het tussenstuk zo licht mogelijk binnen de eisen."
De tekening en het 3D-model komen in ontwerpen/mijn_ontwerp/.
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

server = Server(name="as-ontwerp", instructions=(
    "Tools om een aandrijfas te ontwerpen: opdracht lezen, sterkte, as bouwen, eisen toetsen, doorsnede en tekening. "
    "Reken niet zelf: gebruik de tools. Eenheden staan in de parameternamen. Volgorde: lees_opdracht, "
    "minimale_asdiameter, maak_as, controleer_eisen, doorsnede, maak_tekening."))

for f in tools.TOOLS.values():
    server.tool()(f)                                   # de docstring wordt de beschrijving voor het model

if __name__ == "__main__":
    logging.info("start, tools: %s", list(tools.TOOLS))
    server.run()
