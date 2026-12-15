src=open('nlm_build.py').read(); exec(src.split("U=[]\nraw={}")[0])
import json
D=json.load(open('site/data.json'))
E=lambda o:get(f"https://data.brreg.no/enhetsregisteret/api/enheter/{o}")
new=[]
v=unit(E('915635520'),'Skole','Diakonale stiftelser og NMS',tilordning='bekreftet')
v.update(orgs=['Andre'],skoletype='Høgskole',eiere=[dict(navn=n,parents=[],niva='sentralt',kilde='https://www.vid.no/om/organisasjonen/',bekreftet=True) for n in ['Diakonhjemmet stiftelse (majoritetseier, 54,6 %)','Stiftelsen Diakonova Haraldsplass','Stiftelsen Betanien','Det Norske Misjonsselskap (NMS)']],
  merknad='Eies gjennom VID Holding AS. Ca. 6000 studenter. Studiesteder i Oslo, Bergen, Stavanger, Sandnes, Tromsø, Sandvika og Helgeland.')
new.append(v)
m=unit(E('917387079'),'Skole','Selveiende stiftelse',tilordning='bekreftet')
m.update(orgs=['Andre'],skoletype='Høgskole',eiere=[dict(navn='MF vitenskapelig høyskole STI (selveiende stiftelse)',parents=[],niva='sentralt',kilde='https://mf.no',bekreftet=True)],
  merknad='Uavhengig vitenskapelig høyskole stiftet i 1907, organisert som stiftelse. Utdanner blant annet prester og kateketer til Den norske kirke.')
new.append(m)
t=get("https://data.brreg.no/enhetsregisteret/api/underenheter/926495674")
t['forretningsadresse']=t.get('beliggenhetsadresse'); t['organisasjonsform']=t.get('organisasjonsform') or {'kode':'BEDR'}
tf=unit(t,'Skole','Statlig: Universitetet i Oslo',tilordning='bekreftet'); tf['regnskap']={}
tf.update(navn='DET TEOLOGISKE FAKULTET (TF), UNIVERSITETET I OSLO',orgs=['Andre'],skoletype='Universitet (statlig)',hjemmeside='www.tf.uio.no',
  eiere=[dict(navn='Universitetet i Oslo (staten)',parents=[],niva='sentralt',kilde='https://www.tf.uio.no',bekreftet=True)],
  merknad='Statlig fakultet ved UiO, ikke en kristen eier. Tatt med fordi det utdanner prester og teologer. Har ikke eget regnskap.')
new.append(tf)
for u in new:
    u.pop('org_eier',None); print(u['navn'],u['kommune'],u['lat'],u['geo'],list(u['regnskap'].items())[-1:] if u['regnskap'] else None)
D['enheter']=[u for u in D['enheter'] if u.get('org') not in {x['org'] for x in new}]+new
D['logg'].append('VID vitenskapelige høgskole, MF vitenskapelig høyskole og Det teologiske fakultet ved UiO er lagt inn under «Andre eiere» med eiere fra VIDs årsrapport og MFs vedtekter. TF er statlig og merket som det.')
json.dump(D,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
