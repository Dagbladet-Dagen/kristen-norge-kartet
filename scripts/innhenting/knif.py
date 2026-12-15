exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json
D=json.load(open('site/data.json'));U=D['enheter']
U[:]=[u for u in U if u.get('org')!='991206825']
def mk(o,typ,vis,krets):
    e=get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
    u=unit(e,typ,krets,tilordning='bekreftet'); u.pop('org_eier',None)
    u.update(orgs=['Fellesorganer og interesse'],vis_navn=vis,kilde='Enhetsregisteret og Aksjonærregisteret (via proff.no)')
    if not u.get('lat'): u['nomap']=True
    return u
K=[('980404706','Nasjonalt','KNIF AS',None),('974476495','Selskap/eiendom','Knif Regnskap AS','KNIF AS og datterselskaper'),('826941642','Selskap/eiendom','Knif Fundraising AS','KNIF AS og datterselskaper'),('828547712','Selskap/eiendom','Knif Media AS','KNIF AS og datterselskaper'),('926941666','Selskap/eiendom','Knif Innkjøp AS','KNIF AS og datterselskaper'),('991206825','Selskap/eiendom','Storebrand Knif Trygghet Forsikring AS','KNIF AS og datterselskaper')]
ex={u.get('org') for u in U}
N=[mk(*k) for k in K if k[0] not in ex]
U.extend(N)
D['knif']={'eiere':[['Frelsesarmeen',13.84],['Kirkens Bymisjon',12.25],['NLM',11.77],['KA (Hovedorganisasjonen)',10.90],['Normisjon',8.89],['ImF',5.02],['NMS',3.22],['KFUK-KFUM Norge',3.09],['Pinsebevegelsen',2.75],['Blå Kors Norge',2.32]],'ovrige':{'antall':53,'andel':25.97},
 'eier_av':[['Knif Regnskap AS',100,'974476495'],['Knif Innkjøp AS',100,'926941666'],['Knif Media AS',100,'828547712'],['Knif Fundraising AS',100,'826941642'],['Storebrand Knif Trygghet Forsikring AS',24.99,'991206825'],['Hamnøy AS',20.0,'921432232'],['Knif Jobb AS (inaktiv)',50,'931975242']],
 'kilde':'Aksjonærregisteret via proff.no, desember 2026. Knif AS har 63 aksjonærer; de ti største vises.'}
D['logg'].append('KNIF AS er lagt inn med datterselskaper og eieroversikt fra Aksjonærregisteret. KNIF Trygghet er erstattet av KNIF AS som hovedenhet.')
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
for u in N: print(u['vis_navn'],list((u.get('regnskap') or {}).get('2025',{}).values())[:3])
