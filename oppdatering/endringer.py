#!/usr/bin/env python3
"""Sjekker alle enhetene i site/data.json mot åpne registre og lager en endringsrapport.

Kjør:  python3 oppdatering/endringer.py            (lager rapporter/endringer-ÅÅÅÅ-MM-DD.md og .json)
       python3 oppdatering/endringer.py --oppdater (skriver også nye regnskapstall og elevtall inn i data.json)

Hva som sjekkes:
  * Enhetsregisteret: slettet, konkurs, under avvikling, nytt navn, ny adresse, nytt antall ansatte
  * Regnskapsregisteret: nytt regnskapsår, store endringer i inntekter, negativ egenkapital
  * Nye enheter: nyregistrerte enheter med kristne nøkkelord i navnet siste 45 dager

Rapporten er laget for å kunne sendes rett til redaksjonen og markedsavdelingen.
Ingen pålogging eller nøkler trengs; alle kildene er åpne.
"""
import json, re, sys, datetime as dt, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROT = Path(__file__).resolve().parents[1]
DATA = ROT / "site" / "data.json"
GRUNNLAG = ROT / "oppdatering" / "grunnlag.json"   # registerets navn, adresse og ansatte ved forrige kjøring
UT = ROT / "rapporter"
# Søkeord mot Enhetsregisteret, og et strengere mønster navnet må passe for å bli foreslått
NOKKELORD = ["MENIGHET", "INDREMISJON", "MISJON", "BEDEHUS", "KRISTEN", "KRISTNE", "PINSE", "FRIKIRKE", "FRIKYRKJE",
             "BIBEL", "NORMISJON", "KFUK", "KFUM", "FRELSESARMEEN", "BLÅ KORS", "LEIRSTED", "KIRKE", "KYRKJE"]
MONSTER = re.compile(r"\b(MENIGHET\w*|INDREMISJON\w*|MISJON\w*|BEDEHUS\w*|KRISTEN|KRISTNE|KRISTELIG\w*|PINSE\w*|"
                     r"FRIKIRKE\w*|FRIKYRKJE\w*|BIBEL\w*|NORMISJON|KFUK|KFUM|FRELSESARMEEN\w*|BLÅ KORS|LEIRSTED\w*|"
                     r"\w*KIRKE[NA]?|\w*KYRKJE[NA]?)\b")
ORGFORMER = {"FLI", "STI", "AS", "SA", "ANNA", "ASA", "DA"}
STOR_ENDRING = 0.25          # 25 % endring i driftsinntekter regnes som nyhet
MIN_INNTEKT = 5_000_000      # ... men bare for enheter med minst 5 mill. i inntekter


def hent(url):
    for forsok in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Dagen-Marked-kartet/1.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return {"__status": e.code}
            time.sleep(1 + forsok)
        except Exception:
            time.sleep(1 + forsok)
    return None


def regnskap(org):
    r = hent(f"https://data.brreg.no/regnskapsregisteret/regnskap/{org}")
    if not isinstance(r, list):
        return {}
    ut = {}
    for x in r:
        if x.get("regnskapstype") != "SELSKAP":
            continue
        res = x.get("resultatregnskapResultat") or {}
        ut[x["regnskapsperiode"]["tilDato"][:4]] = dict(
            inntekter=((res.get("driftsresultat") or {}).get("driftsinntekter") or {}).get("sumDriftsinntekter"),
            resultat=res.get("aarsresultat"),
            eiendeler=(x.get("eiendeler") or {}).get("sumEiendeler"),
            egenkapital=((x.get("egenkapitalGjeld") or {}).get("egenkapital") or {}).get("sumEgenkapital"))
    return dict(sorted(ut.items()))


def sjekk(u):
    org = u.get("org")
    funn = []
    if not org:
        return u, funn, None
    sti = "underenheter" if u.get("underenhet") else "enheter"
    e = hent(f"https://data.brreg.no/enhetsregisteret/api/{sti}/{org}")
    if e is None:
        return u, [("feil", "Fikk ikke svar fra Enhetsregisteret")], None
    if e.get("__status") in (404, 410) and sti == "enheter":
        e2 = hent(f"https://data.brreg.no/enhetsregisteret/api/underenheter/{org}")
        if e2 and not e2.get("__status"):
            e, sti = e2, "underenheter"
    if e.get("__status") in (404, 410):
        return u, [("slettet", "Finnes ikke lenger i Enhetsregisteret")], None
    if e.get("slettedato"):
        funn.append(("slettet", f"Slettet {e['slettedato']}"))
    if e.get("konkurs"):
        funn.append(("konkurs", "Konkurs registrert"))
    if e.get("underAvvikling") or e.get("underTvangsavviklingEllerTvangsopplosning"):
        funn.append(("avvikling", "Under avvikling"))
    a = e.get("forretningsadresse") or e.get("beliggenhetsadresse") or e.get("postadresse") or {}
    ans = e.get("antallAnsatte") if e.get("harRegistrertAntallAnsatte", True) else None
    naa = {"navn": e.get("navn"), "postnr": a.get("postnummer"),
           "adresse": f"{', '.join(a.get('adresse') or [])}, {a.get('postnummer','')} {a.get('poststed','')}".strip(", "),
           "ansatte": ans}
    f = GML.get(org)
    if f:
        if naa["navn"] and f.get("navn") and naa["navn"].upper() != f["navn"].upper():
            funn.append(("navn", f"Nytt navn i registeret: {naa['navn']} (før: {f['navn']})"))
        if naa["postnr"] and f.get("postnr") and naa["postnr"] != f["postnr"]:
            funn.append(("adresse", f"Ny adresse: {naa['adresse']}"))
        g = f.get("ansatte")
        if ans is not None and g not in (None, 0) and abs(ans - g) >= max(5, 0.3 * g):
            funn.append(("ansatte", f"Ansatte: {g} → {ans}"))
    NYTT_GRUNNLAG[org] = naa
    nytt = None
    if sti == "enheter" and (u.get("regnskap") or u.get("orgform") in ("AS", "STI", "ASA", "SA")):
        rg = regnskap(org)
        gml = u.get("regnskap") or {}
        nye_aar = [y for y in rg if y not in gml]
        if nye_aar:
            nytt = rg
            y = nye_aar[-1]
            ny, forrige = rg[y], rg.get(str(int(y) - 1)) or {}
            tekst = f"Nytt regnskap {y}: inntekter {mill(ny.get('inntekter'))}, resultat {mill(ny.get('resultat'))}"
            funn.append(("regnskap", tekst))
            a1, a0 = ny.get("inntekter"), forrige.get("inntekter")
            if a1 and a0 and max(a1, a0) >= MIN_INNTEKT and abs(a1 / a0 - 1) >= STOR_ENDRING:
                funn.append(("nyhet", f"Inntektene endret seg {round((a1/a0-1)*100):+d} % fra {int(y)-1} til {y}"))
            ek, ek0 = ny.get("egenkapital"), forrige.get("egenkapital")
            if ek is not None and ek < 0 and (ek0 is None or ek0 >= 0):
                funn.append(("nyhet", f"Egenkapitalen har blitt negativ ({mill(ek)})"))
            if ny.get("resultat") is not None and ny["resultat"] < -1_000_000 and (forrige.get("resultat") or 0) >= 0:
                funn.append(("nyhet", f"Gikk fra overskudd til underskudd på {mill(ny['resultat'])}"))
    return u, funn, nytt


GML, NYTT_GRUNNLAG = {}, {}


def mill(v):
    return "–" if v is None else f"{v/1e6:,.1f} mill.".replace(",", " ").replace(".", ",")


def nye_enheter(kjente):
    fra = (dt.date.today() - dt.timedelta(days=45)).isoformat()
    ut = {}
    for ord_ in NOKKELORD:
        q = urllib.parse.urlencode({"navn": ord_, "fraRegistreringsdatoEnhetsregisteret": fra, "size": 200})
        d = hent(f"https://data.brreg.no/enhetsregisteret/api/enheter?{q}") or {}
        for e in d.get("_embedded", {}).get("enheter", []):
            if (e["organisasjonsnummer"] not in kjente and e["organisasjonsform"]["kode"] in ORGFORMER
                    and MONSTER.search(e["navn"].upper()) and not e.get("slettedato")):
                a = e.get("forretningsadresse") or e.get("postadresse") or {}
                ut[e["organisasjonsnummer"]] = (e["navn"], e["organisasjonsform"]["kode"], (a.get("kommune") or "").title(),
                                                e.get("registreringsdatoEnhetsregisteret"))
    return ut


def main():
    oppdater = "--oppdater" in sys.argv
    if GRUNNLAG.exists():
        GML.update(json.loads(GRUNNLAG.read_text(encoding="utf-8")))
    forste = not GML
    D = json.loads(DATA.read_text(encoding="utf-8"))
    E = D["enheter"]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(sjekk, E))
    kjente = {u.get("org") for u in E if u.get("org")}
    nye = nye_enheter(kjente)

    idag = dt.date.today().isoformat()
    grupper = {}
    for u, funn, nytt in res:
        for typ, tekst in funn:
            grupper.setdefault(typ, []).append((u, tekst))
        if oppdater and nytt:
            u["regnskap"] = nytt

    TITLER = [("nyhet", "Mulige nyhetssaker"), ("konkurs", "Konkurs"), ("avvikling", "Under avvikling"),
              ("slettet", "Slettet eller borte fra registeret"), ("navn", "Nytt navn"), ("adresse", "Ny adresse"),
              ("ansatte", "Stor endring i antall ansatte"), ("regnskap", "Nye regnskaper"), ("feil", "Kunne ikke sjekkes")]
    linjer = [f"# Endringer i kristen-Norge – {idag}", "",
              f"Sjekket {len(E)} enheter mot Enhetsregisteret og Regnskapsregisteret.", ""]
    if forste:
        linjer += ["Første kjøring: navn, adresser og ansatte er lagret som grunnlag. Endringer i disse vises fra neste kjøring.", ""]
    oppsum = {}
    for typ, tittel in TITLER:
        L = grupper.get(typ, [])
        oppsum[typ] = len(L)
        if not L:
            continue
        linjer += [f"## {tittel} ({len(L)})", ""]
        for u, tekst in sorted(L, key=lambda x: x[0].get("navn", "")):
            org = ", ".join(u.get("orgs") or [])
            linjer.append(f"- **{u.get('vis_navn') or u.get('navn')}** ({u.get('kommune') or '–'}, {org}) – {tekst} · org.nr. {u.get('org')}")
        linjer.append("")
    if nye:
        linjer += [f"## Nyregistrerte enheter som kan høre hjemme i kartet ({len(nye)})", "",
                   "Må vurderes manuelt før de legges inn.", ""]
        for org, (navn, form, kom, reg) in sorted(nye.items(), key=lambda x: x[1][0]):
            linjer.append(f"- {navn} ({form}, {kom or '–'}), registrert {reg} · org.nr. {org}")
        linjer.append("")
    oppsum["nye_kandidater"] = len(nye)

    GRUNNLAG.write_text(json.dumps({**GML, **NYTT_GRUNNLAG}, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    UT.mkdir(exist_ok=True)
    (UT / f"endringer-{idag}.md").write_text("\n".join(linjer), encoding="utf-8")
    (UT / f"endringer-{idag}.json").write_text(json.dumps({
        "dato": idag, "oppsummering": oppsum,
        "funn": [{"org": u.get("org"), "navn": u.get("navn"), "type": t, "tekst": x} for u, f, _ in res for t, x in f],
        "nye_kandidater": [{"org": k, "navn": v[0], "orgform": v[1], "kommune": v[2], "registrert": v[3]} for k, v in nye.items()],
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    if oppdater:
        D["hentet"] = idag
        if oppsum.get("regnskap"):
            D.setdefault("logg", []).append(f"Automatisk oppdatering {idag}: {oppsum['regnskap']} nye regnskaper lagt inn")
        DATA.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("\n".join(linjer[:60]))
    print(f"\nRapport: rapporter/endringer-{idag}.md")


if __name__ == "__main__":
    main()
