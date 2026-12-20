from pathlib import Path
import json,math
q=Path(__file__).resolve().parent
p=q.parent.parent/'2026-12-19/G2-R6'
pcb=q.parents[3]/'Numpad-V1/pcb/PCB1.epcb2'
g=json.loads((q/'Geometry.json').read_text())
out,pos,keys=g['out'],g['pos'],g['keys']
s=pcb.read_text('utf8').splitlines()
s=s[max(i for i,l in enumerate(s) if '"docType":"PCB"' in l):]
c={};refs={};nets={};holes=[];paths=[];marks=[];regions=[]
for l in s:
 h,v=l.split('||',1);h=json.loads(h);v=json.loads(v.rstrip('|') or '{}');t=h['type'];i=h.get('id')
 if t=='POLY' and v['layerId']==13:marks.append([n*.0254 for n in v['path'] if type(n)!=str])
 if t=='REGION' and v:regions.append(v)
 if t=='POLY':assert v['layerId'] in (11,13)
 if t=='COMPONENT':c[i]=v
 if t=='ATTR' and v.get('key')=='Designator':refs[v['parentId']]=v['value']
 if t=='PAD_NET':
  _,k,n,*_=json.loads(i)
  if v['padNet']:nets[k,n]=v['padNet']
 if t=='PAD' and not v['plated']:holes.append([v['centerX']*.0254,-v['centerY']*.0254,v['hole']['width']*.0254])
 if t=='POLY' and v['layerId']==11:paths.append(v['path'])
actual={refs[k]:[v['x']*.0254,-v['y']*.0254,v['layerId'],v['angle']] for k,v in c.items()}
assert len(regions)==23
for k,pts in g['zones'].items():
 for layer in ([1] if k.startswith('K') else [1,2]):
  rule={'TRACK','COPPER','FILL'}|({'COMPONENT'} if k.startswith('H') else set())
  assert any(v['layerId']==layer and v['locked'] and set(v['prohibitType'])==rule and math.dist([n*.0254 for n in v['path'][0] if type(n)!=str],[n for x,y in pts+[pts[0]] for n in (x,-y)])<.001 for v in regions),k
print('23 locked regions matched')
assert len(marks)==12
for k,pair in g['stabilizers'].items():
 x,y=keys[int(k[1:])-1]
 for (u,v),sign in zip(pair,(-1,1)):
  assert math.dist([u,v],[x,y+sign*11.9] if k=='K16' else [x+sign*11.9,y])<.001
  for dx,dy in [(2,0),(0,2)]:
   assert min(math.dist(m,[u-dx,-v+dy,u+dx,-v-dy]) for m in marks)<.002
assert actual['MIC1'][2:]==[2,0] and actual['CMIC1'][2]==actual['RMIC1'][2]==2
print(len(actual),len(holes),len(paths),len(nets))
for k,v in g['pos'].items():
 if any(abs(i-j)>.002 for i,j in zip(v,actual[k])):print(k,actual[k])
sch=json.loads((p/'Numpad-V1.enet').read_text('utf-8-sig'))['components']
expected={(v['props']['Designator'],n):pin['net'] for v in sch.values() for n,pin in v['pinInfoMap'].items() if pin['net']}
real={(refs[k],n):v for (k,n),v in nets.items()}
print(len(expected),len(real),list(expected.items()-real.items())[:4])
assert len(set(real.values()))==115 and len(pos)==205 and set(actual)=={v['props']['Designator'] for v in sch.values()}
assert real==expected and len(holes)==25 and len(actual)==205 and len(paths)==1
assert all(math.dist(actual[k],v)<.002 for k,v in pos.items())
assert all(min(math.dist(h,[x,y,d]) for h in holes)<.002 for x,y,d in [(*u,4) for u in keys]+[(*u,2.8) for u in g['holes']])
assert all(10<=x<=123 and 3<=y<=(145 if x>=40 else 36 if x>=35.5 else 34) for x,y,_,_ in actual.values())
assert not any(json.loads(l.split('||')[0])['type'] in ('LINE','ARC','VIA','POUR','FILL','TRACK') for l in s)
base=json.loads((q.parent/'Layout-A/Geometry.json').read_text())
assert all(pos[k]==v for k,v in base['pos'].items())
import csv
with (q/'Placement.csv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f))[1:]
 assert len(rows)==205 and all(math.dist(actual[r[0]],list(map(float,r[1:5])))<.0001 for r in rows)

assert math.dist([v*.0254 for v in paths[0] if type(v)!=str],[v for x,y in out+[out[0]] for v in (x,-y)])<.002
print('PASS: phase 2 geometry and R6 net comparison only')
uid='3b4551a06cc74a44986bf55ca4208dda'
def led(path):
 text=path.read_text('utf8')
 doc=text.split('"uuid":"'+uid+'"',1)[1].split('"type":"DOCHEAD"')[0]
 pads={}
 for l in doc.splitlines()[1:]:
  if '"type":"PAD"' in l:
   v=json.loads(l.split('||')[1].rstrip('|'));pads[v['num']]=v
   assert v['topPasteExpansion']==0 and v['topSolderExpansion']==1.9685
   assert abs(v['defaultPad']['width']*.0254-1.47)<.001
   assert abs(v['centerX']*.0254)-(v['defaultPad']['width']/2+68.926)*.0254>.328
 assert len(pads)==4
 return pads
assert led(pcb)==led(pcb.parents[1]/'sch/Schematic1/04_RGB.esch2')
linked=[json.loads(l.split('||')[1].rstrip('|'))['parentId'] for l in s if '"key":"Footprint"' in l and uid in l]
assert sorted(refs[i] for i in linked)==[f'LED{i:02}' for i in range(1,20)]
print('19 NP033 footprints / 76 pad clearances OK')
