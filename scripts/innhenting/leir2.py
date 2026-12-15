exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,concurrent.futures as cf
D=json.load(open('site/data.json'));U=D['enheter'];BY={u.get('org'):u for u in U if u.get('org')}
FY={'03':'Oslo','11':'Rogaland','15':'Møre og Romsdal','18':'Nordland','31':'Østfold','32':'Akershus','33':'Buskerud','34':'Innlandet','39':'Vestfold','40':'Telemark','42':'Agder','46':'Vestland','50':'Trøndelag','55':'Troms','56':'Finnmark'}
R=dict((n,e) for n,e in json.load(open('data/leir_raw.json')))
fix={'Høgsveen':None,'Sørheim Leirsted':None,'Vaulali':None,'Lyngmo':None,'Vestre Jakobselv Camping':None,'Repparfjord':None}
R.update(fix)
ids={'Sandom Retreat':'959393699','Utstein Pilegrim':'984792875','Gavelstad':'992786167'}
def ent(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
for n,o in ids.items(): R[n]=ent(o)
manual={'Havly Røst':('Havly Røst Hotell og Fiskarheim','Røst','1856'),'Raknestunet':('Raknestunet Ungdomssenter','Raknes','4630'),'Høgsveen':('Høgsveen Retreat- og Gjestegård','Furnes','3411'),
 'Sørheim Leirsted':('Sørheim Leirsted','Sørheim',None),'Hallarheim':('Hallarheim Leirsted','Hallarheim',None),'Prestegården Retreat':('Prestegården Retreatsted',None,None),'Vaulali':('Vaulali Leirsted','Vaulali','1130'),
 'Jeløy Kurs':('Jeløy Kurs- og Konferansesenter','Jeløy','3103'),'Solåsen Pilegrim':('Solåsen Pilegrimsgård','Son','3216'),'Tomasgården':('Tomasgården',None,None),'Stemnestaden':('Stemnestaden Leirsted','Grinde','1160'),
 'Skjærgårdsgospel':('Stiftelsen Skjærgårdsgospel',None,None),'Lyngmo':('Lyngmo Ungdomssenter','Hafslo','4644'),'Vestre Jakobselv Camping':('Vestre Jakobselv Camping og misjonssenter','Vestre Jakobselv','5607'),'Repparfjord':('Repparfjord Camping og Misjonssenter','Repparfjord','5603')}
def sted(navn,knr):
    if not navn: return None
    p={'sok':navn,'utkoordsys':'4258','treffPerSide':5}
    if knr: p['knr']=knr
    d=get("https://ws.geonorge.no/stedsnavn/v1/navn?"+urllib.parse.urlencode(p))
    for x in (d or {}).get('navn',[]):
        r=x.get('representasjonspunkt');k=(x.get('kommuner') or [{}])[0]
        if r: return r.get('nord'),r.get('øst'),k.get('kommunenavn'),k.get('kommunenummer')
OUT=[]
HB=['Bjorliheimen','Havly Røst','Høgsveen','Solheimen Konferansehotell','Raknestunet','Sørheim Leirsted','Holmavatn','Fjelltun Leirsted','Hallarheim','Prestegården Retreat','Laberget','Vaulali','Jeløy Kurs','Brandøy Misjons','Arena Utsyn','Aarholt-tunet','Oven Leirsted','Solåsen Pilegrim','Lia Gård','Hav og Himmel','Stenbekk','Solgry Ungdoms','Innvik Fjordhotell','Sandom Retreat','Fyresdal Kurs','Tonstadli','Utstein Pilegrim','Solstrand Camping','Tomasgården','Strandheim Leirsted','Søvassli','Stemnestaden','Solbukta','Lyngmo','Vestre Jakobselv Camping','Tron Ungdomssenter','Fjell-ly','Evjetun','Hermon Høyfjellssenter','Skoghus','Sætervika','Repparfjord','Hemsedal Høyfjellssenter']
skipped=[]
def mk(n):
    e=R.get(n); kilde='a.dagen.no/herberge' if n in HB else 'Naviga-kunde'
    if e:
        o=e['organisasjonsnummer']
        if o in BY: return ('skip',n,BY[o]['navn'],BY[o]['orgs'])
        full=ent(o) or e
        par=full.get('overordnetEnhet') or e.get('overordnetEnhet')
        org=['Leir- og kurssteder'];krets=None
        if par and par in BY: org=BY[par]['orgs'];krets=BY[par].get('krets')
        u=unit(full,'Leirsted',krets,tilordning='antatt'); u.pop('org_eier',None)
        u['orgs']=org
        if not krets: u['krets']=FY.get((u.get('kommunenr') or '')[:2]) or 'Uten fylke'
        if par and par not in BY:
            pe=ent(par); 
            if pe: u['eier_navn']=pe['navn']
        u['vis_navn']=manual.get(n,(None,))[0] or None
        u['kilde']=kilde; return ('ok',u)
    m=manual.get(n)
    if not m: return ('none',n)
    g=sted(m[1],m[2])
    u=dict(navn=m[0],type='Leirsted',orgs=['Leir- og kurssteder'],utenorg=True,tilordning='antatt',kilde=kilde)
    if g: u.update(lat=g[0],lon=g[1],kommune=g[2],kommunenr=g[3],geo='stedsnavn',krets=FY.get((g[3] or '')[:2]) or 'Uten fylke')
    else: u.update(nomap=True,krets='Uten fylke')
    return ('ok',u)
with cf.ThreadPoolExecutor(6) as x: res=list(x.map(mk,list(R.keys())))
new=[r[1] for r in res if r[0]=='ok']
for r in res:
    if r[0]!='ok': print(r)
for u in new: print(u['navn'],u['orgs'],u.get('kommune'),u.get('krets'),u.get('eier_navn'))
json.dump(new,open('data/leir_units.json','w'),ensure_ascii=False)
