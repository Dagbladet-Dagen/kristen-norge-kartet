import json,re,urllib.request,urllib.parse,concurrent.futures as cf
src=open('nlm_build.py').read().split("U=[]\nraw={}")[0]
exec(src)
def bre(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
def sted(q,fnr=None,knr=None):
    p={'sok':q,'utkoordsys':'4258','treffPerSide':5}
    if fnr: p['fnr']=fnr
    if knr: p['knr']=knr
    d=get("https://ws.geonorge.no/stedsnavn/v1/navn?"+urllib.parse.urlencode(p))
    if d and d.get('navn'):
        # foretrekk by/tettsted
        N=sorted(d['navn'],key=lambda n:0 if n['navneobjekttype'] in('By','Tettsted','Tettsteddel','Bydel') else 1)
        n=N[0]; return n['representasjonspunkt']['nord'],n['representasjonspunkt']['øst'],n['kommuner'][0]['kommunenavn']
def from_org(o,typ,org,krets=None,**kw):
    e=bre(o)
    if not e: print('mangler',o); return None
    u=unit(e,typ,krets,tilordning='bekreftet'); u['orgs']=[org]; u.pop('org_eier',None); u.update(kw); return u
P='Pinsebevegelsen'; Y='Ungdom i Oppdrag'
U=[]
# --- Pinsebevegelsen: nasjonalt og organisasjoner
jobs=[('983409555','Nasjonalt',{}),('982565154','Nasjonalt',{'merknad':'Pinsebevegelsens misjons- og bistandsarbeid (Pinse Bistand).'}),
 ('971284684','Institusjon',{'undertype':'Barne- og ungdomsarbeid'}),('977260469','Institusjon',{'undertype':'Ungdomsbevegelse'}),
 ('951675318','Institusjon',{'undertype':'Rusomsorg','navn2':'Stiftelsen Evangeliesenteret'}),('977129583','Institusjon',{'undertype':'Mediemisjon'}),('963060688','Institusjon',{'undertype':'TV'}),
 ('923954937','Institusjon',{'undertype':'Misjon'}),('986004661','Institusjon',{'undertype':'Givertjeneste'}),('985255989','Institusjon',{'undertype':'Tjenestefellesskap'}),
 ('976694430','Institusjon',{'undertype':'Omsorg'}),('976808924','Institusjon',{'undertype':'Fengselsarbeid'}),('977125901','Institusjon',{'undertype':'Misjonærhjem'}),
 ('993470708','Skole',{'skoletype':'Høgskole'}),('889193352','Skole',{'skoletype':'Bibelskole'}),('974950960','Skole',{'skoletype':'Bibelskole'}),('980892158','Skole',{'skoletype':'Bibelskole'}),
 ('974938170','Skole',{'skoletype':'Bibelskole'}),('896740202','Skole',{'skoletype':'Bibelskole'}),('974974770','Skole',{'skoletype':'Bibelskole'}),('988890022','Skole',{'skoletype':'Fagskole'}),
 ('931069160','Skole',{'skoletype':'Folkehøgskole'}),('869971642','Skole',{'skoletype':'Folkehøgskole'})]
with cf.ThreadPoolExecutor(8) as ex: U+=[u for u in ex.map(lambda j:from_org(j[0],j[1],P,**j[2]),jobs) if u]
# Evangeliesenterets avdelinger
ES=[('Evangeliesenteret Østerbo (rehabilitering)','Halden','Rehabilitering'),('Østerbo videregående skole','Halden','Skole'),('Evangeliesenteret Varna (rehabilitering)','Våler','Rehabilitering'),
 ('Evangeliesenteret Brubakken (LAR-nedtrapping)','Drangedal','Behandling'),('Evangeliesenteret Mjølløst (for kvinner)','Sandefjord','Rehabilitering'),('Evangeliesenteret Fjordtun (for menn)','Gran','Rehabilitering')]
STEDQ={'Evangeliesenteret Østerbo (rehabilitering)':('Østerbo','3101'),'Østerbo videregående skole':('Østerbo','3101'),'Evangeliesenteret Varna (rehabilitering)':('Varna','3110'),'Evangeliesenteret Brubakken (LAR-nedtrapping)':('Brubakken','4016'),'Evangeliesenteret Mjølløst (for kvinner)':('Mjølløst','3907'),'Evangeliesenteret Fjordtun (for menn)':('Fjordtun','3446')}
for n,k,t in ES:
    q,knr=STEDQ[n]; g=sted(q,knr=knr) or sted(k)
    U.append(dict(org=None,navn=n,type='Skole' if t=='Skole' else 'Institusjon',undertype=t,skoletype='Videregående' if t=='Skole' else None,orgs=[P],utenorg=True,kommune=k,lat=g[0] if g else None,lon=g[1] if g else None,geo='omtrentlig (sted)',kilde='https://www.evangeliesenteret.no/'))
KS=['Arendal','Gran','Grimstad','Haugesund','Horten','Jørpeland','Lillehammer','Mandal','Moss','Oslo','Porsgrunn','Sandnes','Stavanger','Tønsberg','Bergen','Hamar','Sandefjord','Ålesund','Mjøndalen','Leknes','Elverum','Trondheim','Gjøvik','Flekkefjord','Strømmen','Risør']
for k in KS:
    g=sted(k)
    U.append(dict(org=None,navn=f'Evangeliesenteret kontaktsenter {k}',type='Institusjon',undertype='Kontaktsenter',orgs=[P],utenorg=True,kommune=g[2] if g else k,lat=g[0] if g else None,lon=g[1] if g else None,geo='omtrentlig (sted)',kilde='https://www.evangeliesenteret.no/tjenester/kontaktsenter'))
# skoler uten eget org.nr.
for n,q,src in [('Kristiansand Bibelskole','Kristiansand','https://www.krsbibelskole.no/'),('Bibelkurs i Stadt (Filadelfia Stadt)','Stadlandet','https://www.filadelfiastadt.no/bibelskule'),('Bibelskolen Equip, Hamar','Hamar','https://www.livets-senter.no/bibelskole')]:
    g=sted(q)
    U.append(dict(org=None,navn=n,type='Skole',skoletype='Bibelskole',orgs=[P],utenorg=True,kommune=g[2] if g else '',lat=g[0] if g else None,lon=g[1] if g else None,geo='omtrentlig (sted)',kilde=src))
# menigheter
M=json.load(open('data/pinse_men.json'))
U+=M
REG=sorted({m['krets'] for m in M})
for r in REG: U.append(dict(org=None,navn=r,type='Region',krets=r,orgs=[P],utenorg=True,nomap=True,tilordning='bekreftet',kilde='https://pinsebevegelsen.no/menighet/kirker'))
# --- Ungdom i Oppdrag
y=from_org('994890883','Nasjonalt',Y); U.append(y)
BASES=[('UiO Grimerud',('Grimerudvegen 77','2312'),None,'https://www.grimerud.no/'),('UiO Borgen',('Larsvollen 6','9046'),None,'https://www.uioborgen.no/'),('UiO Nordland (Røsvik)',None,('Røsvik','1845'),'https://www.uionordland.no/'),
 ('UiO Ålesund',('Kipervikgata 19','6003'),None,'https://www.ywamaalesund.com/'),('UiO Rogaland',('Solastrandvegen 208','4055'),None,'https://ywamrogaland.no/'),('UiO Kristiansand (Skjærgårdsheimen)',('Skjærgårdsveien 20','4625'),None,'https://ywamkristiansand.no/'),
 ('UiO Skien',('Kongens gate 1','3717'),None,'https://www.ywamskien.com/'),('UiO Oslo',None,('Oslo','0301'),'https://www.ywamoslo.no/'),('UiO Sogndal (Sogn kloster)',None,('Sogndal','4640'),'https://www.instagram.com/ywamsogndal/'),('UiO Namdalen',None,('Namsos','5007'),'https://www.facebook.com/ywamnamdalen/')]
for n,adr,st,web in BASES:
    if adr: g=geo_addr(*adr); geo='adresse'
    else: s=sted(st[0],knr=st[1]); g=s[:2] if s else None; geo='omtrentlig (sted)'
    U.append(dict(org=None,navn=n,type='Region',undertype='Base',krets=n,orgs=[Y],utenorg=True,hjemmeside=web,adresse=adr[0] if adr else None,postnr=adr[1] if adr else None,lat=g[0] if g else None,lon=g[1] if g else None,geo=geo,tilordning='bekreftet',kilde='https://www.ywam.no/locations',
       merknad='Basene er avdelinger i Stiftelsen Ungdom i Oppdrag og har ikke egne organisasjonsnumre.'))
g=geo_addr('Skjærgårdsveien 20','4625')
U.append(dict(org=None,navn='YWAM Ships Norway',type='Institusjon',undertype='Skipsmisjon',krets='UiO Kristiansand (Skjærgårdsheimen)',orgs=[Y],utenorg=True,hjemmeside='https://www.ywamships.no/en/',lat=g[0]+0.002,lon=g[1]+0.003,geo='adresse',kilde='https://www.ywamships.no/en/'))
for o,t,kr,kw in [('936105947','Selskap/eiendom','UiO Grimerud',{}),('931879235','Barnehage','UiO Grimerud',{}),('930275565','Barnehage','UiO Grimerud',{}),('930275603','Barnehage','UiO Grimerud',{}),('971546417','Skole','UiO Grimerud',{'skoletype':'Grunnskole'})]:
    u=from_org(o,t,Y,kr,**kw)
    if u: U.append(u)
for u in U:
    u.pop('org_eier',None)
    if u.get('navn2'): u['navn']=u.pop('navn2')
json.dump(U,open('data/py_raw.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(U),collections.Counter((u['orgs'][0],u['type']) for u in U)); print('uten pos',[u['navn'] for u in U if not u.get('lat') and not u.get('nomap')])
