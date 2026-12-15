exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,concurrent.futures as cf
FY={'03':'Oslo','11':'Rogaland','15':'Møre og Romsdal','18':'Nordland','31':'Østfold','32':'Akershus','33':'Buskerud','34':'Innlandet','39':'Vestfold','40':'Telemark','42':'Agder','46':'Vestland','50':'Trøndelag','55':'Troms','56':'Finnmark'}
def fylke(e):
    a=e.get('forretningsadresse') or e.get('beliggenhetsadresse') or e.get('postadresse') or {}
    return FY.get((a.get('kommunenummer') or '')[:2])
C=json.load(open('data/nye_kand.json'))
D=json.load(open('site/data.json'));EX={u.get('org') for u in D['enheter'] if u.get('org')}
out=[]
for o,e,t,k,til,x in C:
    n=e['navn'].upper()
    if o=='Den katolske kirke':
        if t=='Nasjonalt' and e['organisasjonsnummer'] not in ('938431744','992431687') and not re.search(r'DEN KATOLSKE KIRKE I MIDT NORGE|TROMSØ STIFT DEN KATOLSKE',n):
            if re.search(r'KATOLSKE? (MENIGHET|KIRKE)$|^ST .*KATOLSK',n) and not re.search(r'NORDISK|TAMILSK',n): t='Lokal forening'
            elif re.search(r'BIBELSKOLE',n): t='Skole'
            else: continue
        if e.get('_under')=='938431744' and e['navn'].upper()=='OSLO KATOLSKE BISPEDØMME': continue
        if re.search(r'KATEKESE|TAMILSK|NORDISK',n): continue
        if t=='Nasjonalt': k={'938431744':'Oslo katolske bispedømme'}.get(e['organisasjonsnummer'],'Trondheim stift' if 'TRONDHEIM' in n else 'Tromsø stift' if 'TROMSØ' in n else k)
    if o=='NMS' and (re.search(r'^NMS .* AS$|NMS (GROUP|HOLDING|INVEST|AUTOMASJON|ESTATE|EIENDOM)|MULITIKULTURELT',n)): continue
    if o=='Misjonskirken' and re.search(r'BORTENNIS|^FAU ',n): continue
    if o=='Metodistkirken' and 'SANGLAGET' in n: continue
    if 'SØNDAGSSKOLE' in n: t='Lokal forening' if 'TUNET' not in n else 'Leirsted'
    if 'TEOLOGISKE SEMINAR' in n: t='Skole'
    if n=='BAPTISTKIRKEN NORGE': t='Nasjonalt'
    out.append([o,e,t,k,til,x])
def ent(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
for o,t in [('954087808','Lokal forening'),('986344942','Lokal forening'),('971513217','Lokal forening'),('915797032','Lokal forening'),('992041366','Lokal forening'),('954673502','Lokal forening'),('971387378','Lokal forening'),('971316454','Lokal forening'),('994161652','Lokal forening'),('960276965','Lokal forening'),('925402257','Leirsted')]:
    if o in EX: continue
    e=ent(o); out.append(['Frittstående karismatiske',e,t,fylke(e),'antatt',None])
SURV={'Misjonskirken':'Misjonskirken','Frelsesarmeen':'Frelsesarmeen'}
def mk(c):
    o,e,t,k,til,x=c
    try:
        u=unit(e,t,k,tilordning=til)
    except Exception as ex:
        print('ERR',e['navn'],ex); return None
    u.pop('org_eier',None); u['orgs']=[o]
    if t=='Nasjonalt' and o in ('Misjon og bistand','Andre lutherske organisasjoner'): pass
    if x: u['lesere_nevnt']=x['nevnt']; u['vis_navn']=x['kort']
    if e.get('_under'): u['undertype']='Underenhet'
    u['kilde']='Enhetsregisteret, navnesøk' if til!='bekreftet' else 'Enhetsregisteret'
    return u
with cf.ThreadPoolExecutor(8) as ex: R=[u for u in ex.map(mk,out) if u]
print(len(R))
json.dump(R,open('data/nye_units.json','w'),ensure_ascii=False)
import collections;print(collections.Counter(u['orgs'][0] for u in R)); print(sum(1 for u in R if not u.get('lat')),'uten koord')
