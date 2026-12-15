import json,re,urllib.request,urllib.parse,concurrent.futures as cf
src=open('nlm_build.py').read().split("U=[]\nraw={}")[0]
exec(src)
def bre(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
def mk(o,typ,org,krets=None,**kw):
    e=bre(o)
    if not e: return None
    u=unit(e,typ,krets,tilordning=kw.pop('tilordning','bekreftet')); u['orgs']=[org]; u.pop('org_eier',None); u.update(kw); return u
U=[]
# DELK
DK='DELK'
DM=['990281203','997694872','988196231','989459341','996333590','926052365','916749171','996812707','996363538','989141074','996266273','988910155','895835382','922690316']
jobs=[('970540903','Nasjonalt',{}),('934031148','Institusjon',{'undertype':'Barne- og ungdomsarbeid'}),('997738659','Institusjon',{'undertype':'Forlag'}),('933954854','Selskap/eiendom',{}),('925273120','Barnehage',{})]
jobs+=[(o,'Lokal forening',{'undertype':'Menighet'}) for o in DM]
with cf.ThreadPoolExecutor(8) as ex: U+=[u for u in ex.map(lambda j:mk(j[0],j[1],DK,**j[2]),jobs) if u]
for u in U:
    u['navn']=re.sub(r'\s*-?\s*,?\s*DET EVANGELISK-LUTHERSKE KIRKESAMFUNN$','',u['navn']) if u['type']=='Lokal forening' else u['navn']
d=get("https://ws.geonorge.no/stedsnavn/v1/navn?"+urllib.parse.urlencode({'sok':'Høgsveen','utkoordsys':'4258','treffPerSide':1}))
if d and d.get('navn'):
    p=d['navn'][0]['representasjonspunkt']
    U.append(dict(org=None,navn='Høgsveen retreat',type='Leirsted',orgs=[DK],utenorg=True,kommune=d['navn'][0]['kommuner'][0]['kommunenavn'],lat=p['nord'],lon=p['øst'],geo='omtrentlig (sted)',kilde='https://www.delk.no/delk/virksomheter/'))
# Frikirken
FK='Frikirken'
B=json.load(open('fri/brreg_FRIKIRKE.json'))+json.load(open('fri/brreg_FRIKYRKJE.json'))
PRES={'871428212':'Frikirken Nordre presbyterium','992798416':'Frikirken Søndre presbyterium','996563693':'Frikirken Vestre presbyterium','997205359':'Frikirken Østre presbyterium'}
def pres(knr):
    f=(knr or '')[:2]
    if f in('18','50','55','56'): return 'Frikirken Nordre presbyterium'
    if f in('11','46','15'): return 'Frikirken Vestre presbyterium'
    if f=='42': return 'Frikirken Søndre presbyterium'
    return 'Frikirken Østre presbyterium'
men=[];other=[]
for e in B:
    n=e['navn']; o=e['organisasjonsnummer']
    if o in PRES or o in('963558406','974230356'): continue
    if re.search(r'MENIGHET|KYRKJELYD|^DEN EVANGELISK|FRIKIRKE$|FRIKYRKJE$|FRIKIRKE DEN EVANGELISK|FRIKYRKJE DEN EVANGELISK|FRIKIRKE TRONDHEIM',n) and not re.search(r'SPEIDER|KOR$|SØNDAGSSKOLE|BARNEGOSPEL|FRIK$|B-TWEEN|KRIK|FORMIDDAGSTREFF|FRIBU|LOVSANG|MEDARBEIDER|UNION',n):
        men.append(o)
men=sorted(set(men))
print('menigheter',len(men))
with cf.ThreadPoolExecutor(8) as ex:
    M=[u for u in ex.map(lambda o:mk(o,'Lokal forening',FK,None,undertype='Menighet',tilordning='antatt'),men) if u]
for u in M:
    u['krets']=pres(u.get('kommunenr'))
    u['navn']=re.sub(r'^DEN EVANGELISKE? LUTHERSKE FRIK(IRKE|YRKJE|YRKJA),?\s*(.*?)\s*(MENIGHET|KYRKJELYD)$',lambda m:(m.group(2)+' Frikirke').strip(),u['navn'])
U+=M
with cf.ThreadPoolExecutor(4) as ex: U+=[u for u in ex.map(lambda kv:mk(kv[0],'Region',FK,kv[1]),PRES.items()) if u]
U.append(mk('963558406','Nasjonalt',FK))
for o,t,kw in [('960474074','Institusjon',{'undertype':'Barne- og ungdomsarbeid (FriBU)'})]:
    u=mk(o,t,FK,**kw); U.append(u)
U=[u for u in U if u]
json.dump(U,open('data/df_raw.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(U),collections.Counter((u['orgs'][0],u['type']) for u in U)); print([u['navn'] for u in M][:80])
