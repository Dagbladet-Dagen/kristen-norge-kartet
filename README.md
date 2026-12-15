# Kristen-Norge på kartet · Dagen Marked

En interaktiv markedsanalyse av kristen-Norge. Kartet viser alle kirkesamfunn, organisasjoner, menigheter, lokallag, skoler, barnehager, leirsteder, medier og andre virksomheter vi har funnet. For hver enhet viser det adresse, eierskap, regnskap og elevtall der det finnes.

Produktet er laget av Dagen Marked. Det er ment som en fordel for annonsører, og kan også selges som tilgang på faktura. Siden sier selv at den kan inneholde feil.

## Innhold

| Mappe | Hva |
|---|---|
| `site/` | Selve siden: `index.html` (alt i én fil, d3 + topojson fra CDN), `data.json` (alle enhetene), kartfiler og logo |
| `oppdatering/endringer.py` | Sjekker alle enhetene mot Enhetsregisteret og Regnskapsregisteret og lager en endringsrapport |
| `rapporter/` | Endringsrapportene, én per kjøring (`endringer-ÅÅÅÅ-MM-DD.md` og `.json`) |
| `scripts/innhenting/` | Skriptene som bygde datagrunnlaget første gang, per organisasjon. Brukes som oppslag når nye organisasjoner skal legges til |
| `.github/workflows/endringer.yml` | Kjører endringssjekken automatisk den 1. hver måned og legger rapporten som en issue |

## Se siden lokalt

```bash
cd site && python3 -m http.server 8765
# åpne http://localhost:8765
```

## Oppdatere dataene

```bash
python3 oppdatering/endringer.py             # bare rapport
python3 oppdatering/endringer.py --oppdater  # rapport + skriver nye regnskapsår inn i site/data.json
```

Skriptet bruker bare åpne kilder. Det trenger ingen nøkler eller pålogging.

| Kilde | Hva | Når nye tall kommer |
|---|---|---|
| Enhetsregisteret (data.brreg.no) | Navn, adresse, organisasjonsform, ansatte, sletting, konkurs | Løpende |
| Regnskapsregisteret | Driftsinntekter, resultat, eiendeler, egenkapital | Sommer og høst |
| Udir (NSR og statistikkportalen) | Elevtall for grunnskole og videregående | Desember |
| DBH (HK-dir) | Studenttall for høyere utdanning | Mars |
| Aksjonærregisteret (via proff.no) | Eiere av aksjeselskaper, brukt for medier og KNIF | Én gang i året |
| Kartverket | Koordinater for adresser | Ved behov |

## Datamodell (`site/data.json`)

- `enheter`: liste over enheter. Viktigste felt:
  - `org`: organisasjonsnummer.
  - `navn` og `vis_navn`.
  - `type`: Nasjonalt, Region, Lokal forening, Skole, Barnehage, Leirsted, Institusjon eller Selskap/eiendom.
  - `orgs`: hvilke organisasjoner eller kategorier enheten hører til.
  - `krets` og `tilordning`.
  - `eiere`: med kilde.
  - `regnskap`: per år.
  - `skoletype` og `elevtall`.
  - `alias`: andre navn enheten er kjent som, for eksempel fra KFF.
  - `underenhet` og `driver`: for skoler som drives av et felles selskap, for eksempel Tryggheim vgs.
- `kretsstat`, `knif`, `medieeiere`: hjelpedata for egne seksjoner.
- `logg`: rettelser som er gjort, og som vises på siden.

## Publisering

Siden ligger i dag som en delt artifact i Claude, tilgjengelig for Dagen-organisasjonen. Skal den publiseres på a.dagen.no eller et annet Dagen-nettsted i Labrador, gjelder de vanlige reglene i `CLAUDE.md`.

## Avgrensninger

- Tilhørighet til krets eller region er noen steder antatt ut fra kommune. Dette er merket i dataene.
- Lokallag uten eget organisasjonsnummer er bare med der organisasjonen selv har lister.
- Eierandeler i delt eierskap er fordelt likt mellom eierne når de faktiske andelene ikke er kjent.
- Den norske kirke (DNK) er foreløpig ikke med.
