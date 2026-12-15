exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json
D=json.load(open('site/data.json'));U=D['enheter']
B={u['navn']:u for u in U if 'Ungdom i Oppdrag' in u['orgs'] and u['type']=='Region'}
DTS={'UiO Grimerud':'Fire and Fragrance DTS (vinter og høst)',
 'UiO Rogaland':'Backpack DTS, Medical Ships DTS, Back to Jerusalem DTS, Reach DTS og Wind and Waves DTS',
 'UiO Ålesund':'Creative DTS og Outdoor DTS (vår og høst)',
 'UiO Skien':'Spring DTS, Fall DTS og Changemaker DTS',
 'UiO Borgen':'Northern Lights DTS',
 'UiO Nordland (Røsvik)':'Trail DTS',
 'UiO Kristiansand (Skjærgårdsheimen)':'Zeal DTS'}
U[:]=[u for u in U if not u['navn'].startswith('DTS ')]
for b,kurs in DTS.items():
    base=B[b]
    U.append(dict(navn='DTS '+b.replace('UiO ',''),type='Skole',skoletype='Bibelskole',skoletype_kilde='DTS',orgs=['Ungdom i Oppdrag'],krets=b,tilordning='bekreftet',
      kommune=base.get('kommune'),kommunenr=base.get('kommunenr'),postnr=base.get('postnr'),poststed=base.get('poststed'),adresse=base.get('adresse'),
      lat=base['lat']+0.0006,lon=base['lon']+0.0009,geo=base.get('geo'),hjemmeside='www.ywam.no/dts',utenorg=True,
      eiere=[dict(navn=b,parents=['Ungdom i Oppdrag'],niva='krets',kilde='https://www.ywam.no/dts',bekreftet=True)],
      merknad=f'Discipleship Training School (disippelskole), 5–6 måneder med undervisning og utreise. Kurs 2027: {kurs}. Drives av basen og har ikke eget organisasjonsnummer.'))
    print(b,base.get('kommune'))
# Fjellbibelskolen
g=geo_addr('Kvenhaugo 11','3560')
U[:]=[u for u in U if u['navn']!='Fjellbibelskolen']
U.append(dict(navn='Fjellbibelskolen',type='Skole',skoletype='Bibelskole',skoletype_kilde='Bibelskole',orgs=['Andre'],krets='Hemsedal Høyfjellssenter',tilordning='bekreftet',
  kommune='Hemsedal',kommunenr='3330',postnr='3560',poststed='Hemsedal',adresse='Kvenhaugo 11',lat=g[0],lon=g[1],geo='adresse',hjemmeside='fjells.no/fjellbibelskolen',utenorg=True,
  eiere=[dict(navn='Hemsedal Høyfjellssenter AS (eid av Stiftelsen Hemsedal Høyfjellssenter)',parents=[],niva='sentralt',kilde='https://fjells.no/',bekreftet=True)],
  merknad='Bibelskole på Hemsedal Høyfjellssenter (tidligere KRIK Høyfjellssenter): høstkurs på 12 uker, sommerkurset Opptur og tenåringskurset Momentum. Senteret er et kristent fjellhotell og kurssted.'))
D['logg'].append('Skolene er delt inn etter skoletype: grunnskole, ungdomsskole, videregående, kombinerte skoler, bibelskole, folkehøgskole og høyere utdanning. Inndelingen bygger på Enhetsregisteret, Kristne Friskolers Forbund og skolenavnet. DTS-skolene til Ungdom i Oppdrag (fra ywam.no) og Fjellbibelskolen i Hemsedal er lagt inn.')
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
print(g, len(U))
