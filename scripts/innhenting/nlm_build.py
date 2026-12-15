import json,re,urllib.request,urllib.parse,time,statistics,concurrent.futures as cf
def get(u):
    for _ in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as r: return json.load(r)
        except Exception: time.sleep(1)
def brreg_search(q,pages=10):
    res={};p=0
    while True:
        d=get("https://data.brreg.no/enhetsregisteret/api/enheter?"+urllib.parse.urlencode({'navn':q,'size':200,'page':p})) or {}
        for e in d.get('_embedded',{}).get('enheter',[]): res[e['organisasjonsnummer']]=e
        p+=1
        if p>=d.get('page',{}).get('totalPages',0) or p>=pages: break
    return res
def geo_addr(a,pn):
    d=get("https://ws.geonorge.no/adresser/v1/sok?"+urllib.parse.urlencode({'sok':a,'postnummer':pn,'treffPerSide':1,'utkoordsys':'4258'}))
    if d and d.get('adresser'): p=d['adresser'][0]['representasjonspunkt']; return p['lat'],p['lon']
def geo_postnr(pn):
    d=get("https://ws.geonorge.no/adresser/v1/sok?"+urllib.parse.urlencode({'postnummer':pn,'treffPerSide':200,'utkoordsys':'4258'}))
    if d and d.get('adresser'):
        P=[x['representasjonspunkt'] for x in d['adresser']]; return statistics.median(p['lat'] for p in P),statistics.median(p['lon'] for p in P)
def regnskap(org):
    r=get(f"https://data.brreg.no/regnskapsregisteret/regnskap/{org}") or []; rg={}
    for x in r:
        if x['regnskapstype']!='SELSKAP': continue
        res=x.get('resultatregnskapResultat') or {}
        rg[x['regnskapsperiode']['tilDato'][:4]]=dict(inntekter=((res.get('driftsresultat') or {}).get('driftsinntekter') or {}).get('sumDriftsinntekter'),resultat=res.get('aarsresultat'),eiendeler=(x.get('eiendeler') or {}).get('sumEiendeler'),egenkapital=((x.get('egenkapitalGjeld') or {}).get('egenkapital') or {}).get('sumEgenkapital'))
    return dict(sorted(rg.items()))
def unit(e,typ,region,**kw):
    a=e.get('forretningsadresse') or e.get('postadresse') or {}
    g=None
    for line in reversed(a.get('adresse') or []):
        if line.strip(): g=geo_addr(line,a.get('postnummer'))
        if g: break
    geo='adresse' if g else None
    if not g and a.get('postnummer'): g=geo_postnr(a['postnummer']); geo='postnummer (midtpunkt)' if g else None
    u=dict(org=e['organisasjonsnummer'],navn=e['navn'],type=typ,krets=region,tilordning=kw.pop('tilordning','antatt'),
        kommune=(a.get('kommune') or '').title(),kommunenr=a.get('kommunenummer'),postnr=a.get('postnummer'),poststed=(a.get('poststed') or '').title(),
        adresse=', '.join(a.get('adresse') or []),hjemmeside=e.get('hjemmeside'),stiftet=e.get('stiftelsesdato'),orgform=e['organisasjonsform']['kode'],
        naering=(e.get('naeringskode1') or {}).get('beskrivelse'),ansatte=e.get('antallAnsatte') if e.get('harRegistrertAntallAnsatte') else None,
        lat=g[0] if g else None,lon=g[1] if g else None,geo=geo,regnskap=regnskap(e['organisasjonsnummer']),org_eier='NLM')
    u.update(kw); return u
# regioner etter fylke/kommune (fra nlm.no)
def region(kom,knr):
    f=(knr or '')[:2]; k=(kom or '').upper()
    if f=='50' or k=='AURE' or k in ('RANA','RØDØY','HEMNES','VEFSN','GRANE','HATTFJELLDAL','ALSTAHAUG','LEIRFJORD','VEVELSTAD','HERØY','DØNNA','NESNA','LURØY','TRÆNA','BRØNNØY','SØMNA','BINDAL','VEGA'): 
        if f=='18' or k=='AURE' or f=='50': return 'NLM Midt-Norge'
    if f in('18','55','56'): return 'NLM Nord'
    if f=='15': return 'NLM Nordvest'
    if f in('03','31','32','33','34','39'): return 'NLM Øst'
    if f in('40','42') and k not in('SIRDAL','FLEKKEFJORD','KVINESDAL'): return 'NLM Sør'
    if f=='11' or k in('SIRDAL','FLEKKEFJORD','KVINESDAL','STORD','FITJAR','BØMLO','KVINNHERAD','TYSNES','SVEIO','ETNE','ULLENSVANG','EIDFJORD','AUSTEVOLL'): return 'NLM Sørvest'
    if f=='46': return 'NLM Vest'
    return None
REG={'NLM Midt-Norge':('Stokmovegen 7A','7500'),'NLM Nord':('Nordborgveien 8','9300'),'NLM Nordvest':('Spjelkavikvegen 132','6010'),'NLM Øst':('Sinsenveien 25','0572'),
     'NLM Sør':('Kristian IVs gate 35','4612'),'NLM Sørvest':('Jærveien 107','4318'),'NLM Vest':('Sigurds gate 6','5015')}
U=[]
raw={}
for q in ['NLM','MISJONSSAMBAND','NORSK LUTHERSK MISJONSSAMBAND']: raw.update(brreg_search(q))
print('treff',len(raw))
cand=[]
for o,e in raw.items():
    n=e['navn'].upper()
    if e.get('slettedato') or e.get('konkurs') or e.get('underAvvikling'): continue
    if not (re.search(r'(^|[\s(/-])NLM($|[\s)/,-])',n) or 'MISJONSSAMBAND' in n): continue
    cand.append(e)
print('kandidater',len(cand))
nat=None
def classify(e):
    n=e['navn'].upper(); nk=(e.get('naeringskode1') or {}).get('kode','') or ''
    if e['organisasjonsnummer']=='958497497' or n=='NORSK LUTHERSK MISJONSSAMBAND': return 'Nasjonalt'
    if re.search(r'REGION|NLM (MIDT|NORD|SØR|VEST|ØST)\b',n) and not re.search(r'LAG|FORENING|FORSAMLING',n): return 'Region'
    if nk.startswith('85'): return 'Skole'
    if nk.startswith('88.91') or 'BARNEHAGE' in n: return 'Barnehage'
    if e['organisasjonsform']['kode']=='AS' or nk.startswith('68') or nk.startswith('47'): return 'Selskap/eiendom'
    return 'Lokal forening'
def mk(e):
    t=classify(e); a=e.get('forretningsadresse') or e.get('postadresse') or {}
    r=region(a.get('kommune'),a.get('kommunenummer'))
    return unit(e,t,None if t=='Nasjonalt' else r)
with cf.ThreadPoolExecutor(8) as ex: U=list(ex.map(mk,cand))
# regionkontorer som egne noder hvis de ikke finnes
have_reg={u['krets'] for u in U if u['type']=='Region'}
for rn,(a,pn) in REG.items():
    g=geo_addr(a,pn)
    U.append(dict(org=None,navn=rn+' (regionkontor)',type='Region',krets=rn,tilordning='bekreftet',utenorg=True,adresse=a,postnr=pn,lat=g[0] if g else None,lon=g[1] if g else None,geo='adresse',regnskap={},org_eier='NLM',kilde='https://www.nlm.no/arbeid-i-norge/regioner/'))
for u in U:
    if u['type']=='Region' and u.get('org'): u['type']='Lokal forening' if re.search(r'LAG|FORENING',u['navn']) else 'Selskap/eiendom'
json.dump(U,open('data/nlm_raw.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(U),collections.Counter(u['type'] for u in U),collections.Counter(u['krets'] for u in U))
