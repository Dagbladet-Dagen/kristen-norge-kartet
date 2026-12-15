exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,collections
D=json.load(open('site/data.json'));U=D['enheter']
def niva(u):
    n=u['navn'].upper(); st=u.get('skoletype_kilde') or u.get('skoletype') or ''; na=(u.get('naering') or '').lower(); k=(u.get('kff') or '').lower()
    if 'DTS' in n: return 'Bibelskole'
    if st=='Folkehøgskole' or 'FOLKEHØ' in n: return 'Folkehøgskole'
    if st in('Høgskole','Universitet (statlig)','Fagskole') or 'HØGSKOLE' in n or 'HØYSKOLE' in n or 'OFFISERSSKOLE' in n or 'FAKULTET' in n:
        if 'BIBELSKOLE' not in n: return 'Høyere utdanning'
    if 'klasse' in k[:40] and ('1.-10' in k or '1. - 10' in k or '1.-7' in k or '1. - 7' in k):  # OKS-tilfellet
        return 'Grunnskole'
    if st=='Bibelskole' or 'BIBEL' in n or 'JOSEF AKADEMI' in n: return 'Bibelskole'
    if st=='Grunnskole og videregående': return 'Grunnskole og vgs'
    if st=='Videregående' or 'videregående' in na or re.search(r'VGS|VIDAREGÅANDE|VIDEREGÅENDE|GYMNAS|SKOLESKIPET|KRISTELIG GYMNASIUM',n): return 'Videregående'
    if re.search(r'8\.\s*-\s*10',k) or (re.search(r'UNGDOMSSK',n) and not re.search(r'BARNE',n)): return 'Ungdomsskole'
    return 'Grunnskole'
for u in U:
    if u['type']!='Skole': continue
    if 'skoletype_kilde' not in u: u['skoletype_kilde']=u.get('skoletype')
    u['skoletype']=niva(u)
print(collections.Counter(u['skoletype'] for u in U if u['type']=='Skole'))
for t in ['Ungdomsskole','Grunnskole og vgs','Høyere utdanning','Bibelskole','Videregående']:
    print(t,':',[u['navn'] for u in U if u.get('skoletype')==t])
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
