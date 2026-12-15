import re,json,html,urllib.request,urllib.parse,time,statistics,concurrent.futures as cf
UA={'User-Agent':'Mozilla/5.0'}
def fetch(u):
    for _ in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25) as r: return r.read().decode('utf-8','ignore')
        except Exception: time.sleep(1)
    return ''
REG={'nord':'Pinse Region Nord','trondelag':'Pinse Region Trøndelag','moreogromsdal':'Pinse Region Møre og Romsdal','vestland':'Pinse Region Vestland','rogaland':'Pinse Region Rogaland','agder':'Pinse Region Agder','telemark':'Pinse Region Telemark','vestfoldogbuskerud':'Pinse Region Buskerud og Vestfold','innlandet':'Pinse Region Innlandet','oslo':'Pinse Region Oslo og omegn','ostfoldogfollo':'Pinse Region Østfold og Follo'}
L=[]
for k,r in REG.items():
    h=open(f'pinse/k_{k}.html',encoding='utf-8',errors='ignore').read()
    seg=h[h.find('<content'):h.find('<footer')]
    for blk in re.split(r'<div class="organization">',seg)[1:]:
        m=re.search(r'href="(/menighet/kirke/people_organization/(\d+))">(.*?)</a>',blk,re.S)
        if not m: continue
        note=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',blk.split('</a>',1)[1]))).strip()
        L.append(dict(pid=m.group(2),navn=html.unescape(m.group(3)).strip(),region=r,notat=note))
print('menigheter',len(L))
def det(x):
    h=fetch('https://pinsebevegelsen.no/menighet/kirke/people_organization/'+x['pid'])
    a=re.search(r'class="contact-address">(.*?)</table>',h,re.S)
    parts=[html.unescape(p).strip() for p in re.findall(r'<span>([^<]*)</span>',a.group(1))] if a else []
    parts=[p for p in parts if p and p.lower()!='norge']
    x['adr']=parts
    web=re.findall(r'href="(https?://(?!pinsebevegelsen|d1nizz|www\.facebook|www\.instagram|www\.youtube|intranett|mailchi)[^"]+)"',h[h.find('<content'):h.find('<footer')])
    x['web']=web[0] if web else None
    return x
with cf.ThreadPoolExecutor(10) as ex: L=list(ex.map(det,L))
json.dump(L,open('pinse/menigheter.json','w'),ensure_ascii=False,indent=1)
print(sum(1 for x in L if x['adr']),'med adresse'); print(L[:3])
