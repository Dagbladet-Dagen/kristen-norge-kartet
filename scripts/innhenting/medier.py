exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,concurrent.futures as cf
D=json.load(open('site/data.json'));U=D['enheter']
M=[('985257965','TV Visjon Norge','TV og radio'),('818414692','Kanal 10 Norge','TV og radio'),('931676016','Stiftelsen Kanal 10','TV og radio'),('927200481','TV12 Norge','TV og radio'),('998573688','Kristen TV Haugalandet','TV og radio'),('988755109','P7 Kristen Riksradio','TV og radio'),
('837983452','Dagen','Aviser og blader'),('876279002','Vårt Land','Aviser og blader'),('986108432','Vårt Lands Bladmisjon','Aviser og blader'),('860033682','Bladet Evangelisten','Aviser og blader'),('971422858','Kristelig Pressekontor (KPK)','Aviser og blader'),
('889204982','Hermon Forlag','Forlag og bokhandel'),('916708890','Ventura Forlag','Forlag og bokhandel'),('917221812','Bok og Media','Forlag og bokhandel'),('935453925','Proklamedia','Forlag og bokhandel'),('816014492','Bergen Kristne Bokhandel','Forlag og bokhandel'),
('930096393','2323 Media','Produksjon og mediearbeid'),('992532343','Damaris Norge','Produksjon og mediearbeid'),('971492996','Senter for Tro og Medier','Produksjon og mediearbeid'),('993052264','Kristen Media Norge','Produksjon og mediearbeid')]
U[:]=[u for u in U if u.get('org')!='971492996']
ex={u.get('org') for u in U}
def mk(t):
    o,l,k=t
    if o in ex: return None
    e=get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
    u=unit(e,'Institusjon',k,tilordning='bekreftet'); u.pop('org_eier',None)
    u.update(orgs=['Kristne medier'],vis_navn=l,undertype='Medier',kilde='Enhetsregisteret')
    if not u.get('lat'): u['nomap']=True
    return u
with cf.ThreadPoolExecutor(8) as x: N=[u for u in x.map(mk,M) if u]
U.extend(N)
D['logg'].append('Ny kategori for kristne medier: TV og radio, aviser og blader, forlag og bokhandler og medieproduksjon. Senter for Tro og Medier er flyttet hit fra misjon og bistand.')
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
for u in N: print(u['vis_navn'],u['kommune'],list((u.get('regnskap') or {}).get('2025',{}).values())[:2])
