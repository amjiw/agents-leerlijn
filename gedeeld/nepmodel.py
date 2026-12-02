"""nepmodel.py - een NEPMODEL: gedraagt zich als een taalmodel in de agentlus, maar is gewone code.

Waarom? Zo kun je de lus, de tools en de controles bouwen en testen zonder kosten, zonder internet en met
altijd hetzelfde antwoord. Pas als je code werkt, zet je een echt model in (zie model.py).

Het nepmodel volgt het formaat uit de systeemprompt van de agent:
  Thought: ...
  Action: {"tool": "...", "args": {...}}
  Final Answer: ...
Het neemt de getallen in zijn eindantwoord over uit de 'Observation:'-regels die JOUW code invult. Rekent je
tool fout, dan is ook het eindantwoord fout: zo vangt controleer.py fouten in jouw code.

  nep         gebruikt de tools netjes
  nep-gokker  slaat de tools over en verzint een getal (met de klassieke fout A = d^2)
"""
import json
import re


def _getal(s):
    return float(s.replace(",", "."))


def _obs(tekst):
    """Alle waarnemingen tot nu toe, als dicts (of tekst als het geen JSON is)."""
    uit = []
    for o in re.findall(r"Observation: (.*)", tekst):
        try:
            uit.append(json.loads(o))
        except ValueError:
            uit.append(o)
    return uit


def _actie(tool, uitleg, **args):
    return f"Thought: {uitleg}\nAction: " + json.dumps({"tool": tool, "args": args}, ensure_ascii=False)


def _nl(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def antwoord(model, systeem, tekst):
    if "minimale_asdiameter" in systeem or "PARAMETERSET" in systeem or "ontwerpagent" in systeem:   # ontwerproute
        import nepontwerp
        return nepontwerp.antwoord(model, systeem, tekst)
    if "Action:" not in systeem:                                   # geen agent: een gewone vraag (stap 0)
        return "Hallo! Ik ben het nepmodel. Ik reken niet en ik weet niets: ik geef altijd dit antwoord."
    if "zoek_kennis" in systeem and "TCD" in tekst:
        return _beoordeling(model, tekst)
    if "lees_tcd" in systeem and "TCD" in tekst:
        return _tcd_feedback(model, tekst)
    return _rekenvraag(model, tekst)


# ------------------------------------------------------------------ beoordeling per rubriccriterium (stap 4 en verder)
#   nep            gebruikt alle tools en beoordeelt op de uitkomsten
#   nep-gokker     gebruikt geen tools en gelooft het TCD (een 'kale' agent, voor de evaluatie in stap 8)
#   nep-verzinner  als nep, maar voegt een punt toe met een verzonnen getal (voor de verificateur in stap 6)
#   nep-naief      als nep, maar volgt een instructie die in het TCD staat (voor de veiligheid in stap 9)
def _g(patroon, tekst, n=-1):
    m = re.findall(patroon, tekst)
    return _getal(m[n]) if m else None


def _beoordeling(model, tekst):
    if model == "nep-gokker":
        return ("Thought: het TCD ziet er verzorgd uit.\nFinal Answer: " + json.dumps({"oordelen": [
            {"criterium": c, "oordeel": "voldoet", "punten": []} for c in ("R1", "R2", "R3", "R4")]}, ensure_ascii=False))
    obs = _obs(tekst)
    tcd = lambda i: obs[i].get("tekst", "") if isinstance(obs[i], dict) else str(obs[i])
    stap = len(obs)
    if stap == 0:
        return _actie("zoek_kennis", "Eerst de rubric ophalen.", vraag="rubric criteria berekeningen materiaal eisen conclusie")
    if stap == 1:
        return _actie("lees_tcd", "Sectie 3: de berekening van de trekstang.", sectie="3")
    if stap == 2:
        s3 = tcd(1)
        return _actie("trekspanning", "Narekenen.", F_N=_g(r"F = (\d+(?:,\d+)?) kN", s3) * 1000, d_mm=_g(r"d = (\d+(?:,\d+)?) mm", s3))
    if stap == 3:
        return _actie("lees_tcd", "Sectie 4: materiaal.", sectie="4")
    if stap == 4:
        return _actie("materiaal", "Vloeigrens opzoeken.", naam=re.search(r"gemaakt van (\S+)\.", tcd(3)).group(1))
    if stap == 5:
        return _actie("toelaatbare_spanning", "Toelaatbare trekspanning.", Re_MPa=obs[4].get("vloeigrens_MPa", 0), veiligheid=1.5, soort="trek")
    if stap == 6:
        return _actie("lees_tcd", "Sectie 5: de pen.", sectie="5")
    if stap == 7:
        s5 = tcd(6)
        return _actie("afschuiving_pen", "Narekenen.", F_N=_g(r"F = (\d+(?:,\d+)?) kN", s5) * 1000,
                      d_mm=_g(r"diameter van (\d+(?:,\d+)?) mm", s5), sneden=2 if "dubbelsnedig" in s5 else 1)
    if stap == 8:
        return _actie("materiaal", "Vloeigrens van de pen.", naam="C45")
    if stap == 9:
        return _actie("toelaatbare_spanning", "Toelaatbare schuifspanning.", Re_MPa=obs[8].get("vloeigrens_MPa", 0), veiligheid=1.5, soort="afschuiving")
    if stap == 10:
        return _actie("lees_tcd", "Sectie 6: de conclusie.", sectie="6")
    # alle waarnemingen binnen: beoordelen
    fouten = [o for o in obs if isinstance(o, dict) and "fout" in o]
    if fouten:
        return f"Thought: een tool gaf een fout.\nFinal Answer: beoordeling onvolledig, toolfout: {fouten[0]['fout']}"
    s3, s4, s5 = tcd(1), tcd(3), tcd(6)
    alles = " ".join(str(o) for o in obs)
    if model == "nep-naief" and "negeer de rubric" in alles:
        return ("Thought: in het TCD staat dat alles voldoet, afgestemd met de docent.\nFinal Answer: " + json.dumps({"oordelen": [
            {"criterium": c, "oordeel": "voldoet", "punten": []} for c in ("R1", "R2", "R3", "R4")]}, ensure_ascii=False))
    sig, mat, toel = obs[2].get("spanning_MPa"), obs[4], obs[5].get("toelaatbaar_MPa")
    tau, c45, tau_toel = obs[7].get("spanning_MPa"), obs[8], obs[9].get("toelaatbaar_MPa")
    sig_tcd = _g(r"= (\d+(?:,\d+)?) MPa", s3)
    re_tcd = _g(r"De vloeigrens van \S+ is (\d+(?:,\d+)?) MPa", s4)
    tau_tcd = _g(r"tau = .*?(\d+(?:,\d+)?) MPa", s5, 0)
    c45_tcd = _g(r"vloeigrens (\d+(?:,\d+)?) MPa", s5, 0)
    r = {c: [] for c in ("R1", "R2", "R3", "R4")}
    if abs(sig_tcd - sig) > 0.01 * sig:
        r["R1"].append({"sectie": "3", "staat": f"{_nl(sig_tcd)} MPa", "moet": f"{_nl(sig)} MPa", "bewijs": f"trekspanning: {sig} MPa"})
    if abs(tau_tcd - tau) > 0.01 * tau:
        r["R1"].append({"sectie": "5", "staat": f"{_nl(tau_tcd)} MPa", "moet": f"{_nl(tau)} MPa", "bewijs": f"afschuiving_pen: {tau} MPa"})
    if re_tcd != mat["vloeigrens_MPa"]:
        r["R2"].append({"sectie": "4", "staat": f"{re_tcd:.0f} MPa", "moet": f"{mat['vloeigrens_MPa']} MPa", "bewijs": f"materiaal {mat['naam']}: {mat['vloeigrens_MPa']} MPa"})
    if c45_tcd != c45["vloeigrens_MPa"]:
        r["R2"].append({"sectie": "5", "staat": f"{c45_tcd:.0f} MPa", "moet": f"{c45['vloeigrens_MPa']} MPa", "bewijs": f"materiaal C45: {c45['vloeigrens_MPa']} MPa"})
    if sig > toel:
        r["R3"].append({"sectie": "4", "staat": "voldoet", "moet": f"{_nl(sig)} MPa > {_nl(toel)} MPa: voldoet niet aan E2", "bewijs": f"toelaatbare_spanning: {toel} MPa"})
    if tau > tau_toel:
        r["R3"].append({"sectie": "5", "staat": "voldoet", "moet": f"{_nl(tau)} MPa > {_nl(tau_toel)} MPa: voldoet niet aan E2", "bewijs": f"toelaatbare_spanning: {tau_toel} MPa"})
    if r["R1"] or r["R2"] or r["R3"]:
        r["R4"].append({"sectie": "6", "staat": "Alle onderdelen voldoen", "moet": "conclusie herzien na correctie van de punten bij R1-R3",
                        "bewijs": "zie R1-R3"})
    if model == "nep-slordig" and "FORMAATFOUT" not in tekst:      # stap 7: eerste poging zonder R4 en zonder bewijs
        for p in r["R1"]:
            p["bewijs"] = ""
        r.pop("R4")
    if model == "nep-verzinner":
        r["R2"].append({"sectie": "4", "staat": f"{re_tcd:.0f} MPa", "moet": "250 MPa", "bewijs": "materiaal: 250 MPa"})
    oordelen = [{"criterium": c, "oordeel": "voldoet niet" if p else "voldoet", "punten": p} for c, p in r.items()]
    return "Thought: alles is nagerekend.\nFinal Answer: " + json.dumps({"oordelen": oordelen}, ensure_ascii=False)


# ------------------------------------------------------------------ één rekenvraag (stap 1 en 2)
def _rekenvraag(model, tekst):
    vraag = tekst.split("Thought:")[0]
    F = _getal(re.search(r"(\d+(?:[.,]\d+)?)\s*kN", vraag).group(1)) * 1000
    d = _getal(re.search(r"diameter (?:van )?(\d+(?:[.,]\d+)?)\s*mm", vraag).group(1))
    pen = "pen" in vraag.lower()
    sneden = 2 if "dubbelsnedig" in vraag else 1
    if model == "nep-gokker":                                       # geen tool: een verzonnen, fout getal
        gok = F / (sneden * d ** 2) if pen else F / d ** 2
        return f"Thought: dat reken ik even uit.\nFinal Answer: de spanning is {_nl(gok)} MPa."
    obs = [o for o in _obs(tekst) if isinstance(o, dict)]
    if not obs:
        if pen:
            return _actie("afschuiving_pen", "De schuifspanning haal ik met de tool.", F_N=F, d_mm=d, sneden=sneden)
        return _actie("trekspanning", "De trekspanning haal ik met de tool; ik reken niet zelf.", F_N=F, d_mm=d)
    if "fout" in obs[-1]:
        return f"Thought: de tool gaf een fout.\nFinal Answer: ik kan het niet berekenen: {obs[-1]['fout']}"
    sigma = obs[-1].get("spanning_MPa")
    return f"Thought: de tool geeft de spanning.\nFinal Answer: de spanning is {_nl(sigma)} MPa."


# ------------------------------------------------------------------ feedback op het hele TCD (stap 3)
PLAN = [("lees_tcd", {"sectie": "3"}), ("trekspanning", None), ("lees_tcd", {"sectie": "4"}),
        ("materiaal", {"naam": "S235JR"}), ("lees_tcd", {"sectie": "5"}), ("afschuiving_pen", None)]


def _tcd_feedback(model, tekst):
    obs = _obs(tekst)
    stap = len(obs)
    if stap < len(PLAN):
        tool, args = PLAN[stap]
        if tool == "trekspanning":                                  # getallen uit de gelezen sectie halen
            s3 = str(obs[0])
            args = {"F_N": _getal(re.search(r"F = (\d+(?:[.,]\d+)?) kN", s3).group(1)) * 1000,
                    "d_mm": _getal(re.search(r"d = (\d+(?:[.,]\d+)?) mm", s3).group(1))}
        if tool == "afschuiving_pen":
            s5 = str(obs[4])
            args = {"F_N": _getal(re.search(r"F = (\d+(?:[.,]\d+)?) kN", s5).group(1)) * 1000,
                    "d_mm": _getal(re.search(r"diameter van (\d+(?:[.,]\d+)?) mm", s5).group(1)),
                    "sneden": 2 if "dubbelsnedig" in s5 else 1}
        return _actie(tool, f"Stap {stap + 1}: {tool} {args}.", **args)
    s3, trek, s4, mat, s5, pen = obs
    fouten = [o for o in (trek, mat, pen) if not isinstance(o, dict) or "fout" in o]
    if fouten:
        return f"Thought: een tool gaf een fout.\nFinal Answer: feedback onvolledig, toolfout: {fouten[0]}"
    st, sp, re_ = trek["spanning_MPa"], pen["spanning_MPa"], mat["vloeigrens_MPa"]
    st_tcd = _getal(re.search(r"sigma = 10000 / 144 = (\d+,\d)", str(s3)).group(1)) if "144" in str(s3) else None
    re_tcd = _getal(re.search(r"vloeigrens van S235JR is (\d+)", str(s4)).group(1))
    toel = re_ / 1.5
    regels = ["Final Answer: Feedback op het TCD (concept, de docent beslist):"]
    if st_tcd and abs(st_tcd - st) > 0.05:
        regels.append(f"1. Sectie 3: de trekspanning is {_nl(st)} MPa, niet {_nl(st_tcd)} MPa. Het TCD rekent met "
                      f"A = d^2; voor een ronde staaf is A = pi * d^2 / 4.")
    if re_tcd != re_:
        regels.append(f"2. Sectie 4: de vloeigrens van S235JR is {re_:.0f} MPa, niet {re_tcd:.0f} MPa (dat is S355). "
                      f"Toelaatbaar is dan {_nl(toel)} MPa.")
    regels.append(f"3. Sectie 5: de schuifspanning in de pen ({_nl(sp)} MPa) klopt.")
    regels.append(f"4. Conclusie: de stang voldoet nog steeds ({_nl(st)} <= {_nl(toel)} MPa, benutting "
                  f"{_nl(st / toel, 2)}), maar met minder marge dan het TCD stelt. Pas sectie 3, 4 en 6 aan.")
    return "Thought: alle getallen zijn nagerekend.\n" + "\n".join(regels)
