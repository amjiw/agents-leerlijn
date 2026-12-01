"""controle.py - hulpjes voor de controlescripts van stap 4 en verder (OK/FOUT met een tip)."""
import importlib.util
import sys

UITW = "--uitwerking" in sys.argv
FOUTEN = [0]


def kop(stap, bestand):
    print(f"Stap {stap}: controle van {bestand}")


def check(ok, tekst, hulp):
    print(("  OK    " if ok else "  FOUT  ") + tekst + ("" if ok else f"\n        -> {hulp}"))
    FOUTEN[0] += not ok
    return ok


def laad(naam, pad):
    spec = importlib.util.spec_from_file_location(naam, pad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def agent_module(map_):
    """Laad agent.py van deze stap, met jouw module of (bij --uitwerking) de uitwerking."""
    oud = sys.argv
    sys.argv = [oud[0]] + (["--uitwerking"] if UITW else [])
    try:
        return laad(f"agent_{map_.name}", map_ / "agent.py")
    finally:
        sys.argv = oud


def einde(stap, wat):
    f = FOUTEN[0]
    print(f"\nStap {stap} werkt: {wat}" if not f else f"\n{f} controle(s) mislukt. Los ze op en draai opnieuw.")
    sys.exit(1 if f else 0)
