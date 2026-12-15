exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,concurrent.futures as cf
D=json.load(open('site/data.json'));EX={u.get('org') for u in D['enheter'] if u.get('org')}
FY={'03':'Oslo','11':'Rogaland','15':'Møre og Romsdal','18':'Nordland','31':'Østfold','32':'Akershus','33':'Buskerud','34':'Innlandet','39':'Vestfold','40':'Telemark','42':'Agder','46':'Vestland','50':'Trøndelag','55':'Troms','56':'Finnmark'}
def fylke(e):
    a=e.get('forretningsadresse') or e.get('beliggenhetsadresse') or e.get('postadresse') or {}
    return FY.get((a.get('kommunenummer') or '')[:2])
def kat_bisp(e):
    f=fylke(e); return 'Trondheim stift' if f in('Trøndelag','Møre og Romsdal') else 'Tromsø stift' if f in('Nordland','Troms','Finnmark') else 'Oslo katolske bispedømme'
def typ(e):
    n=(e.get('naeringskode1') or {}).get('kode') or ''; nm=e['navn'].upper()
    if n.startswith('85.1') or 'BARNEHAGE' in nm: return 'Barnehage'
    if n[:4] in('85.2','85.3','85.4','85.5') or re.search(r'SKOLE\b|BIBELSKOLE|HØGSKOLE',nm): return 'Skole'
    if n.startswith('55') or re.search(r'LEIRSTED|LEIRSENTER|STEVNESTED|KURSSENTER|FJELLSTUE',nm): return 'Leirsted'
    if n[:2] in('86','87','88') or re.search(r'STIFTELSE FOR|HJEMMET|HJEM\b|OMSORG|SYKEHJEM|GJENBRUK',nm): return 'Institusjon'
    if n[:2] in('68','41','47','46','58','59','60','70') or e['organisasjonsform']['kode']=='AS': return 'Selskap/eiendom'
    return 'Lokal forening'
def search(terms,pages=4):
    R={}
    for t in terms: R.update(brreg_search(t,pages))
    return R
def under(o):
    d=get(f"https://data.brreg.no/enhetsregisteret/api/underenheter?overordnetEnhet={o}&size=500") or {}
    out=d.get('_embedded',{}).get('underenheter',[])
    for x in out: x['forretningsadresse']=x.get('beliggenhetsadresse') or x.get('postadresse'); x['organisasjonsform']=x.get('organisasjonsform') or {'kode':'BEDR'}; x['_under']=o
    return out
def ent(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
OKF=('FLI','STI','ANNA','AS','SA','BEDR','ORGL')
C=[]  # (org, entity, type, krets, tilordning)
def add(org,es,inc=None,exc=None,krets=None,t=None,til='antatt',nat=False):
    for e in es:
        if not e: continue
        if e['organisasjonsform']['kode'] not in OKF: continue
        if e.get('konkurs') or e.get('underAvvikling') or e.get('slettedato'): continue
        n=e['navn'].upper()
        if inc and not re.search(inc,n): continue
        if exc and re.search(exc,n): continue
        k=krets(e) if callable(krets) else (krets or fylke(e))
        C.append((org,e,'Nasjonalt' if nat else (t or typ(e)),k,til))
X=r'SPEIDER|\bKOR\b|SANGKOR|KORET|KVINNER|GILDE|IDRETT|FOTBALL|BÅTFORENING|VENNER AV|STØTTEFORENING|FAGFORENING|NTL |FORBUND AVD|HUSFLID'
# Misjonskirken
add('Misjonskirken',[e for e in [ent(o) for o in search(['MISJONSKIRKEN NORGE','DET NORSKE MISJONSFORBUND'],1)] ] if False else [],nat=True)
mkh=[e for e in search(['MISJONSKIRKEN NORGE'],1).values() if re.match(r'^MISJONSKIRKEN NORGE$|^DET NORSKE MISJONSFORBUND',e['navn'].upper())]
add('Misjonskirken',mkh,nat=True,til='bekreftet')
add('Misjonskirken',search(['MISJONSKIRKE','MISJONSMENIGHET','MISJONSKIRKA']).values(),inc=r'MISJONSKIRK|MISJONSMENIGHET',exc=X+r'|METODIST|^MISJONSKIRKEN NORGE$')
# Frelsesarmeen
fa=ent('938498318'); add('Frelsesarmeen',[fa],nat=True,til='bekreftet')
add('Frelsesarmeen',[e for e in under('938498318')],exc=r'DIVISJON|HOVEDKONTOR|TERRITORI',til='bekreftet')
add('Frelsesarmeen',search(['FRELSESARMEEN'],2).values(),inc=r'FRELSESARME',exc=X+r'^FRELSESARMEEN$|KONGSVINGER FORRETNING',til='bekreftet')
# Katolske
add('Den katolske kirke',[ent('938431744')],nat=True,til='bekreftet')
add('Den katolske kirke',search(['TRONDHEIM STIFT KATOLSK','KATOLSKE TRONDHEIM STIFT','TROMSØ STIFT','TROMSØ KATOLSKE','STAVANGER BISPEDØMME'],1).values(),inc=r'KATOLSK|STIFT',exc=X+r'NORDISK',nat=True)
add('Den katolske kirke',[e for e in under('938431744')],krets=kat_bisp,til='bekreftet')
add('Den katolske kirke',search(['KATOLSKE MENIGHET','KATOLSK MENIGHET','KATOLSKE KIRKE','KATOLSKE SØSTRE','KATOLSKE'],3).values(),inc=r'KATOLSK',exc=X+r'|NORDISK|STUDENTLAG|LØRDAGSSKOLE|BARNELAG|ERITREISK|VIETNAMESISK|POLSK|LITAUISK|AFRIKANSK|FORUM|GRUPPE|FORENING|KOPTISK|ORTODOKS|GAMMELKATOLSK|FRIKATOLSK|LIBERAL',krets=kat_bisp)
# Baptist
add('Baptistsamfunnet',[e for e in search(['BAPTISTSAMFUNN','BAPTISTSAMFUNNET'],1).values() if re.search(r'BAPTISTSAMFUNN',e['navn'].upper())],nat=True,til='bekreftet')
add('Baptistsamfunnet',search(['BAPTISTMENIGHET','BAPTISTKIRKE','BAPTISTKIRKEN','BAPTIST'],3).values(),inc=r'BAPTIST(MENIGHET|KIRKE)|^BAPTIST NORD$|BAPTISTENES|^UNG BAPTIST$',exc=X+r'|CHURCH|INTERNASJONALE|SOETKIN')
# Metodist
add('Metodistkirken',[ent('974230887')],nat=True,til='bekreftet')
add('Metodistkirken',search(['METODISTKIRKE','METODISTMENIGHET','METODISTKIRKEN'],3).values(),inc=r'METODIST(KIRKE|MENIGHET)|METODISTHJEMMET|DIAKONALE STIFTELSE',exc=X+r'|BARNE- OG UNGDOMSFORBUND|^METODISTKIRKEN I NORGE$')
# DFEF
add('De Frie Evangeliske Forsamlinger',[e for e in search(['DE FRIE EVANGELISKE FORSAMLINGER'],1).values() if re.match(r'^DE FRIE EVANGELISKE FORSAMLINGER',e['navn'].upper())],nat=True,til='bekreftet')
add('De Frie Evangeliske Forsamlinger',search(['FRIE EVANGELISKE FORSAMLING','FRIE EVANGELISKE FORSAML','DFEF'],4).values(),inc=r'FRIE EVANGELISKE FORSAML|DFEF|D\.F\.E\.F',exc=X+r'|^DE FRIE EVANGELISKE FORSAMLINGER')
# Kristent Nettverk
add('Kristent Nettverk',[ent('980336336')],nat=True,til='bekreftet')
add('Kristent Nettverk',search(['KRISTENT FELLESSKAP'],2).values(),inc=r'^KRISTENT FELLESSKAP',exc=X)
# DLKN
add('Den Lutherske Kirke i Norge',[ent('990475415')],nat=True,til='bekreftet')
add('Den Lutherske Kirke i Norge',under('990475415'),til='bekreftet')
# BCC
add('BCC',[ent('979961073')],nat=True,til='bekreftet')
add('BCC',search(['BCC','BRUNSTAD CHRISTIAN CHURCH','BRUNSTAD STEVNESTED','BRUNSTAD KONFERANSESENTER'],3).values(),inc=r'^BCC [A-ZÆØÅ]|BRUNSTAD (CHRISTIAN|STEVNE|KONFERANSE)',exc=X+r'|^BCC AS$|^BCC NORGE$|KRISTIANSEN|ENK')
# NMS
add('NMS',[ent('940325501')],nat=True,til='bekreftet')
add('NMS',search(['MISJONSSELSKAP','NMS GJENBRUK','NMS '],2).values(),inc=r'MISJONSSELSKAP|^NMS |NMS\)',exc=X+r'|LEGAT|EKORNES|^DET NORSKE MISJONSSELSKAP$')
# Andre lutherske
add('Andre lutherske organisasjoner',[ent('971450703')],nat=True,til='bekreftet',krets='Lekmannsmisjonen (NLL)')
add('Andre lutherske organisasjoner',[ent('971524650')],nat=True,til='bekreftet',krets='Laget (NKSS)')
add('Andre lutherske organisasjoner',search(['KRISTELIGE STUDENTLAG','KRISTELIG STUDENTLAG','KRISTELIGE SKOLELAG','KRISTELIGE GYMNASIASTLAG'],2).values(),inc=r'KRISTELIGE? (STUDENT|SKOLE|GYMNASIAST)LAG',exc=X,krets='Laget (NKSS)')
sn=[e for e in search(['SØNDAGSSKOLEN NORGE'],1).values() if e['navn'].upper().startswith('SØNDAGSSKOLEN NORGE')]
add('Andre lutherske organisasjoner',sn,nat=True,til='bekreftet',krets='Søndagsskolen Norge')
add('Andre lutherske organisasjoner',search(['SØNDAGSSKOLE'],3).values(),inc=r'SØNDAGSSKOLE',exc=X+r'|^SØNDAGSSKOLEN NORGE',krets='Søndagsskolen Norge')
# Frittstående karismatiske
add('Frittstående karismatiske',search(['KRISTNE SENTER','KRISTENT SENTER','LEVENDE ORD','CREDOKIRKEN','TROENS BEVIS','ZOE KIRKEN','LIVETS ORD','JESUS CHURCH','OSLO KRISTNE SENTER','KRISTEN SENTER'],3).values(),inc=r'KRISTNE SENTER|KRISTENT SENTER|KRISTEN SENTER|LEVENDE ORD|CREDOKIRKEN|TROENS BEVIS|ZO[EÉ] ?KIRKE|LIVETS ORD|JESUS CHURCH',exc=X+r'|BARNEHAGE|GRUNNSKOLE|BIBELSKOLE|STUDENT|^NORGES KRISTNE')
MB=[('919684550','Åpne Dører',162),('970276432','Stefanusalliansen',87),('980421899','MAF Norge',44),('971467134','Misjon uten grenser',54),('938419264','Misjonsalliansen',44),('935570212','Bibelselskapet',43),('931983342','Norea Mediemisjon',47),('970167978','Den Norske Israelsmisjon',39),('951434353','Kirkens Nødhjelp',24),('943078726','Ingen utelatt',21),('952002139','Strømmestiftelsen',14),('976600746','Mercy Ships',18),('971436514','Caritas Norge',10),('944384448','Kirkens Bymisjon',19),('938555222','Sjømannskirken',13),('971293802','Asia Link',8),('980334600','Wycliffe',9),('971144777','Hjelp jødene hjem',10),('970159223','Den internasjonale kristne ambassade Jerusalem (IKAJ)',6),('913786602','Misjon Sarepta',9),('998995876','Compassion Norge',4),('962323855','Blå Kors Norge',6),('969960702','Gideon',5),('952555103','HimalPartner',3),('971433841','Evangelisk Orientmisjon',2),('955893050','Operasjon Mobilisering',3),('987800852','Øst-Europa Misjonen',5),('971492996','Senter for Tro og Medier',18)]
for o,l,n in MB:
    add('Misjon og bistand',[ent(o)],nat=True,til='bekreftet',krets=l)
    C[-1]=C[-1]+({'nevnt':n,'kort':l},) if C and C[-1][1] and C[-1][1].get('organisasjonsnummer')==o else C[-1]
add('Misjon og bistand',search(['BLÅ KORS'],3).values(),inc=r'BLÅ KORS',exc=X+r'|^BLÅ KORS NORGE$|SKOLE',krets='Blå Kors Norge')
add('Misjon og bistand',search(['KIRKENS BYMISJON'],2).values(),inc=r'BYMISJON',exc=X+r'|^STIFTELSEN KIRKENS BYMISJON$',krets='Kirkens Bymisjon')
# dedupe
seen=set();C2=[]
for c in C:
    o=c[1]['organisasjonsnummer']
    if o in seen or o in EX: continue
    seen.add(o);C2.append(c)
print(len(C),len(C2))
import collections;print(collections.Counter(c[0] for c in C2))
json.dump([[c[0],c[1],c[2],c[3],c[4],(c[5] if len(c)>5 else None)] for c in C2],open('data/nye_kand.json','w'),ensure_ascii=False)
