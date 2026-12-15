exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,concurrent.futures as cf,urllib.parse
FY={'03':'Oslo','11':'Rogaland','15':'Møre og Romsdal','18':'Nordland','31':'Østfold','32':'Akershus','33':'Buskerud','34':'Innlandet','39':'Vestfold','40':'Telemark','42':'Agder','46':'Vestland','50':'Trøndelag','55':'Troms','56':'Finnmark'}
D=json.load(open('site/data.json'));U=D['enheter'];EX={u.get('org') for u in U if u.get('org')}
def ent(o): return get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
def mk(o,org,typ,krets=None,vis=None,kilde='Enhetsregisteret',extra=None):
    if o in EX: return None
    e=ent(o)
    if not e: return None
    u=unit(e,typ,krets,tilordning='bekreftet'); u.pop('org_eier',None); u['orgs']=[org]; u['kilde']=kilde
    if not u.get('krets'): u['krets']=FY.get((u.get('kommunenr') or '')[:2]) or 'Uten fylke'
    if vis: u['vis_navn']=vis
    if extra: u.update(extra)
    if not u.get('lat'): u['nomap']=True
    return u
J=[]
med=[('980768783','Norge IDag','Aviser og blader'),('830012702','Verdinytt','Aviser og blader'),('971454695','Lys over Land','Produksjon og mediearbeid'),('928951979','Kristent Ressurssenter','Produksjon og mediearbeid')]
for o,v,k in med: J.append((o,'Kristne medier','Institusjon',k,v,'Enhetsregisteret',{'undertype':'Medier'}))
mb=[('982199638','Harilastiftelsen HÅP'),('987282053','Stiftelsen KPK-Ukraina'),('938736170','Den indre Sjømannsmisjon'),('993310247','Stiftelsen Mor Far Barn'),('976239334','Kristent Arbeid Blant Arabere'),('971275898','Maritastiftelsen'),('919814888','Maritastiftelsen og Erikshjälpen Second Hand'),('926022601','Lepramisjonen'),('977143454','ADRA Norge'),('971493399','Digni'),('970897003','KABB – Kristent Arbeid Blant Blinde og svaksynte'),('984130570','Norsk Råd for Misjon og Evangelisering'),('980343391','Ordet og Israel'),('927663708','Jungel Aid')]
for o,v in mb: J.append((o,'Misjon og bistand','Nasjonalt',None,v,'Naviga-kunde',None))
fo=[('971273577','Norges Kristne Råd'),('991206825','KNIF Trygghet Forsikring'),('971272554','Norges Kristelige Lege- og Tannlegeforening'),('970534490','KRIK – Kristen Idrettskontakt'),('919984465','Tverrkirkelig'),('981401204','Til Helhet'),('983762530','Kvinner i Nettverk'),('993937738','Bønn for Den norske kirke')]
for o,v in fo: J.append((o,'Fellesorganer og interesse','Nasjonalt',None,v,'Naviga-kunde',None))
with cf.ThreadPoolExecutor(8) as x: N=[u for u in x.map(lambda a:mk(*a),J) if u]
for u in N:
    if u['type']=='Nasjonalt': u['krets']=None
# leirsteder
L=json.load(open('data/leir_units.json'))
def sted(navn,knr=None):
    p={'sok':navn,'utkoordsys':'4258','treffPerSide':5}
    if knr: p['knr']=knr
    d=get("https://ws.geonorge.no/stedsnavn/v1/navn?"+urllib.parse.urlencode(p))
    for x in (d or {}).get('navn',[]):
        r=x.get('representasjonspunkt');k=(x.get('kommuner') or [{}])[0]
        if r: return r.get('nord'),r.get('øst'),k.get('kommunenavn'),k.get('kommunenummer')
fixg={'Høgsveen Retreat- og Gjestegård':('Furnesåsen','3411'),'Stemnestaden Leirsted':('Stemnestaden',None),'Repparfjord Camping og Misjonssenter':('Repparfjord','5603'),'Hallarheim Leirsted':('Hallarheim',None)}
for u in L:
    u['kilde']=u.get('kilde') or 'a.dagen.no/herberge'
    if u['navn']=='Sørheim Leirsted': u.update(nomap=True,lat=None,lon=None,kommune=None,krets='Uten fylke')
    if u['navn'] in fixg and not u.get('lat'):
        g=sted(*fixg[u['navn']])
        if g: u.update(lat=g[0],lon=g[1],kommune=g[2],kommunenr=g[3],geo='stedsnavn',krets=FY.get((g[3] or '')[:2]) or 'Uten fylke',nomap=False)
    if not u.get('lat'): u['nomap']=True
# extra leirsteder from registry
X=json.load(open('data/leir_extra.json'))
pat=r'LEIRSTED|LEIRSTAD|LEIRSENTER|BIBELCAMPING|MISJONSSENTER|PILEGRIMSG|FJELLKYRKJE OG UNGDOMSSENTER|KRISTELIGE UNGDOMSSENTER|SKILBREI UNGDOMSSENTER'
have={u.get('org') for u in L}|EX|{u.get('org') for u in N}
xs=[e for e in X if re.search(pat,e['navn'].upper()) and not re.search(r'NEW LIFE|DRIFT AS|RAVNÅGA|SOLVANG CAMPING',e['navn'].upper()) and e['organisasjonsnummer'] not in have]
def mkx(e):
    u=unit(e,'Leirsted',None,tilordning='antatt'); u.pop('org_eier',None); u['orgs']=['Leir- og kurssteder']; u['kilde']='Enhetsregisteret, navnesøk'
    u['krets']=FY.get((u.get('kommunenr') or '')[:2]) or 'Uten fylke'
    if not u.get('lat'): u['nomap']=True
    return u
with cf.ThreadPoolExecutor(8) as x: XL=list(x.map(mkx,xs))
print('medier/mb/fo',len(N),'leir',len(L),'ekstra leir',len(XL),[u['navn'] for u in XL])
U.extend(N+L+XL)
D['logg'].append('Leir- og kurssteder fra Dagen Herberge, Naviga-kunder og Enhetsregisteret er lagt inn som egen kategori. Flere misjons- og bistandsorganisasjoner, kristne medier (Norge IDag, Verdinytt m.fl.) og en kategori for fellesorganer og interesseorganisasjoner er lagt til.')
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(U))
