import json,urllib.request,concurrent.futures as cf
def g(o):
    try: return json.load(urllib.request.urlopen(f"https://data-nsr.udir.no/v3/enhet/{o}",timeout=25))
    except Exception: return None
D=json.load(open('site/data.json'));S=[u for u in D['enheter'] if u['type']=='Skole' and u.get('org')]
def run(u):
    d=g(u['org'])
    if not d: return u['org'],None
    tot=0;skoler=[];seen=set()
    def take(x):
        if x and x.get('ErSkole') and x.get('ErAktiv') and x.get('Elevtall'):
            skoler.append((x['Navn'],x['Elevtall'],x.get('SkoletrinnGSFra'),x.get('SkoletrinnGSTil'),x.get('SkoletrinnVGSFra'),x.get('SkoletrinnVGSTil')))
    if d.get('ErSkole'): take(d); seen.add(d['Orgnr'])
    for r in d.get('BarnRelasjoner') or []:
        o=r['Enhet']['Orgnr']
        if r['Relasjonstype']['Id']!='1' or o in seen: continue
        seen.add(o); take(g(o))
    return u['org'],skoler
with cf.ThreadPoolExecutor(10) as x: R=dict(x.map(run,S))
n=0
for u in S:
    sk=R.get(u['org'])
    if sk:
        u['elever']={'n':sum(s[1] for s in sk),'skoler':[[s[0],s[1]] for s in sk],'kilde':'Nasjonalt skoleregister (Udir)'}; n+=1
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'skoler med orgnr,',n,'med elevtall, sum',sum(u['elever']['n'] for u in S if u.get('elever')))
import collections
print(collections.Counter(u['skoletype'] for u in S if u.get('elever')), collections.Counter(u['skoletype'] for u in S if not u.get('elever')))
print(sorted([(u['elever']['n'],u['navn']) for u in S if u.get('elever')],reverse=True)[:12])
