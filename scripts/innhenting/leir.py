exec(open('nlm_build.py').read().split("U=[]\nraw={}")[0])
import json,re,concurrent.futures as cf
H=['Bjorliheimen','Havly Røst','Høgsveen','Solheimen Konferansehotell','Raknestunet','Sørheim Leirsted','Holmavatn','Fjelltun Leirsted','Hallarheim','Prestegården Retreat','Laberget','Vaulali','Jeløy Kurs','Brandøy Misjons','Arena Utsyn','Aarholt-tunet','Oven Leirsted','Solåsen Pilegrim','Lia Gård','Hav og Himmel','Stenbekk','Solgry Ungdoms','Innvik Fjordhotell','Sandom Retreat','Fyresdal Kurs','Tonstadli','Utstein Pilegrim','Solstrand Camping','Tomasgården','Strandheim Leirsted','Søvassli','Stemnestaden','Solbukta','Lyngmo','Vestre Jakobselv Camping','Tron Ungdomssenter','Fjell-ly','Evjetun','Hermon Høyfjellssenter','Skoghus','Sætervika','Repparfjord','Hemsedal Høyfjellssenter','Skjærgårdsgospel','Gavelstad','Wallemtunet','Nissedal Bibelcamping']
def norm(s): return set(re.findall(r'[a-zæøå]{3,}',s.lower()))-{'leirsted','stiftelsen','senter','og','for','camping','hotell'}
def find(n):
    r=brreg_search(n.upper(),1)
    best=None;bs=0
    for o,e in r.items():
        if e['organisasjonsform']['kode'] in('ENK','ESEK','BRL','KBO'): continue
        a=norm(n);b=norm(e['navn']);sc=len(a&b)/max(1,len(a))
        if 'LEIR' in e['navn'].upper() or 'SENTER' in e['navn'].upper() or 'STIFTELSE' in e['navn'].upper(): sc+=.05
        if sc>bs: bs,best=sc,e
    return n,(best if bs>=.99 else None),bs
with cf.ThreadPoolExecutor(6) as x: R=list(x.map(find,H))
for n,e,s in R: print(n,'=>',(e['organisasjonsnummer'],e['navn'],e['organisasjonsform']['kode'],(e.get('forretningsadresse') or {}).get('kommune')) if e else None)
json.dump([[n,e] for n,e,s in R],open('data/leir_raw.json','w'),ensure_ascii=False)
