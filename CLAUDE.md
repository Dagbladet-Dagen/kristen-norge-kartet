# CLAUDE.md – Kristen-Norge på kartet

Les README.md først.

## Regler

- All kode og alle data ligger i dette repoet. Endringer gjøres her før noe publiseres.
- `site/index.html` er én selvstendig fil. Hold det slik, og ikke del den opp uten at det er avtalt.
- Ikke legg inn tall fra Dagens leserundersøkelse. Det er bestemt at de ikke skal vises på siden.
- Ikke legg inn interne omsetningstall fra Naviga eller andre kundedata.
- Privatpersoner som eier aksjer slås sammen per selskap og vises aldri med navn.
- Hver enhet skal ha en kilde (`kilde`, eller kilde under `eiere`). Antatt tilhørighet merkes med `tilordning: "antatt"`.
- Rettelser fra redaksjonen eller fra organisasjonene føres i `logg` i data.json.

## Publisering på Dagen-nettsteder (Labrador)

Gjelder bare hvis siden skal publiseres på dagen.no, a.dagen.no eller andre Dagen-nettsteder:

- Bruk oppsettet i et eksisterende konseptrepo i Dagbladet-Dagen som mønster (bygg, stempler, kontroll av det som ligger live).
- Felles kode skal ligge ett sted. På a.dagen.no er det custom tags for nettstedet dagen-a.
- En custom tag skal bare slå til på sidene den er laget for. På alle andre sider gjør den ingenting.
- Lagre aldri i custom tags-panelet uten at brukeren bekrefter det i chatten. Kontroller at SELECT SITE viser riktig nettsted. Det finnes ingen angreknapp.

## Testing

```bash
cd site && python3 -m http.server 8765
```

Sjekk at siden laster uten feil i konsollen. Sjekk også at ingressen viser riktig antall enheter og skoler.
