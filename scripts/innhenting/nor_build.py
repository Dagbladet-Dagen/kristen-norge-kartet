import json,re,sys
src=open('nlm_build.py').read().split("U=[]\nraw={}")[0]
exec(src)
import concurrent.futures as cf
SF={'4602','4640','4641','4642','4643','4644','4645','4646','4647','4648','4649','4650','4651','4635','4636','4637','4638','4639'}
def nreg(kom,knr):
    knr=knr or ''; f=knr[:2]
    if f=='42': return 'Normisjon Agder'
    if f=='46': return 'Normisjon Sogn og Fjordane' if knr in SF else 'Normisjon Hordaland'
    if f=='15': return 'Normisjon Møre'
    if f in('55','56'): return 'Normisjon Nord'
    if f=='18': return 'Normisjon Nordland'
    if f=='11': return 'Normisjon Rogaland'
    if f=='40': return 'Normisjon Telemark'
    if f=='50': return 'Normisjon Trøndelag'
    if f in('39','33'): return 'Normisjon Vestfold og Buskerud'
    if f=='31': return 'Normisjon Østfold'
    if f in('03','32','34'): return 'Normisjon Øst'
REGORG={'970177914':'Normisjon Agder','982958199':'Normisjon Hordaland','883470192':'Normisjon Møre','981966724':'Normisjon Nordland','971038071':'Normisjon Rogaland',
'971569581':'Normisjon Sogn og Fjordane','971545615':'Normisjon Telemark','980999548':'Normisjon Trøndelag','979189877':'Normisjon Vestfold og Buskerud','970353739':'Normisjon Øst','980545202':'Normisjon Østfold'}
NAT={'860474522','933816524','983596428'}
SKIP={'971578742','833963082','936226078','833962582'}
keep=json.load(open('nor/keep.json'))
def classify(o,e):
    n=e['navn'].upper(); nk=(e.get('naeringskode1') or {}).get('kode','') or ''
    if o in NAT: return 'Nasjonalt'
    if o in REGORG: return 'Region'
    if nk.startswith('85.1'): return 'Barnehage'
    if nk.startswith('85'): return 'Skole'
    if e['organisasjonsform']['kode']=='AS' or nk.startswith('68') or nk.startswith('96'): return 'Selskap/eiendom'
    return 'Lokal forening'
def mk(item):
    o,e=item; t=classify(o,e); a=e.get('forretningsadresse') or e.get('postadresse') or {}
    r=REGORG.get(o) or (None if t=='Nasjonalt' else nreg(a.get('kommune'),a.get('kommunenummer')))
    u=unit(e,t,r,tilordning='bekreftet' if o in REGORG else 'antatt')
    u['org_eier']='Normisjon'
    if t=='Skole': u['skoletype']='Bibelskole'
    return u
items=[(o,e) for o,e in keep.items() if o not in SKIP]
with cf.ThreadPoolExecutor(8) as ex: U=list(ex.map(mk,items))
g=geo_addr('Storgata 12','9008')
U.append(dict(org=None,navn='Normisjon Nord (regionkontor)',type='Region',krets='Normisjon Nord',tilordning='bekreftet',utenorg=True,kommune='Tromsø',lat=69.6489,lon=18.9551,geo='omtrentlig (sted)',regnskap={},org_eier='Normisjon',kilde='https://www.normisjon.no/nord/'))
# skoler fra normisjon.no
NAMES={'Bakketun folkehøgskole':'Folkehøgskole','Bjerkely folkehøgskole':'Folkehøgskole','Danvik folkehøgskole':'Folkehøgskole','Trondheimsfjord folkehøgskole':'Folkehøgskole',
'Grenland folkehøgskole':'Folkehøgskole','Haugetun':'Folkehøgskole','Musikkfolkehøgskolen Viken':'Folkehøgskole','Nordfjord folkehøgskule':'Folkehøgskole','Risøy folkehøgskole':'Folkehøgskole',
'Sagavoll folkehøgskole':'Folkehøgskole','Solborg folkehøgskole':'Folkehøgskole','Sunnfjord folkehøgskule':'Folkehøgskole','Tomb videregående skole':'Videregående','Gjennestad videregående skole':'Videregående',
'Øya videregående skole':'Videregående','Kristen videregående skole Nordland':'Videregående','KFskolene':'Grunnskole','Øya ungdomsskole':'Grunnskole','Gå ut senteret':'Bibelskole'}
def look(n):
    d=get("https://data.brreg.no/enhetsregisteret/api/enheter?"+urllib.parse.urlencode({'navn':n,'size':8})) or {}
    E=[e for e in d.get('_embedded',{}).get('enheter',[]) if not e.get('slettedato') and ((e.get('naeringskode1') or {}).get('kode') or '').startswith('85')]
    return E[0] if E else None
found={}
for n,t in NAMES.items():
    e=look(n)
    print(n,'->',(e['organisasjonsnummer'],e['navn']) if e else None)
    if e: found[e['organisasjonsnummer']]=(e,t)
def mks(item):
    o,(e,t)=item; a=e.get('forretningsadresse') or e.get('postadresse') or {}
    u=unit(e,'Skole',nreg(a.get('kommune'),a.get('kommunenummer')),tilordning='geografisk'); u['skoletype']=t; u['org_eier']='Normisjon'; return u
with cf.ThreadPoolExecutor(8) as ex: U+=list(ex.map(mks,found.items()))
# leirsteder
for n in ['Sauevika','IMI Stølen','Horve','Stemnestaden','Dalhøgd','Knattholmen','Strand leirsted','Lia gård']:
    d=get("https://data.brreg.no/enhetsregisteret/api/enheter?"+urllib.parse.urlencode({'navn':n,'size':5})) or {}
    print('LEIR',n,[(e['organisasjonsnummer'],e['navn'],(e.get('naeringskode1') or {}).get('kode'),(e.get('forretningsadresse') or e.get('postadresse') or {}).get('kommune')) for e in d.get('_embedded',{}).get('enheter',[]) if not e.get('slettedato')][:4])
json.dump(U,open('data/nor_raw.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(U),collections.Counter(u['type'] for u in U),collections.Counter(u['krets'] for u in U))
