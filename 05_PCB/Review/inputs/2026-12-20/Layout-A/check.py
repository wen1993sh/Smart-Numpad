from pathlib import Path
import json,math
q=Path(__file__).resolve().parent
p=q.parent.parent/'2026-12-19/G2-R6'
pcb=q.parents[3]/'Numpad-V1/pcb/PCB1.epcb2'
g=json.loads((q/'Geometry.json').read_text())
out,pos,keys=g['out'],g['pos'],g['keys']
s=pcb.read_text('utf8').splitlines()
s=s[max(i for i,l in enumerate(s) if '"docType":"PCB"' in l):]
c={};refs={};nets={};holes=[];paths=[]
for l in s:
 h,v=l.split('||',1);h=json.loads(h);v=json.loads(v.rstrip('|') or '{}');t=h['type'];i=h.get('id')
 if t=='COMPONENT':c[i]=v
 if t=='ATTR' and v.get('key')=='Designator':refs[v['parentId']]=v['value']
 if t=='PAD_NET':
  _,k,n,*_=json.loads(i)
  if v['padNet']:nets[k,n]=v['padNet']
 if t=='PAD' and not v['plated']:holes.append([v['centerX']*.0254,-v['centerY']*.0254,v['hole']['width']*.0254])
 if t=='POLY' and v['layerId']==11:paths.append(v['path'])
actual={refs[k]:[v['x']*.0254,-v['y']*.0254,v['layerId'],v['angle']] for k,v in c.items()}
print(len(actual),len(holes),len(paths),len(nets))
for k,v in g['pos'].items():
 if any(abs(i-j)>.002 for i,j in zip(v,actual[k])):print(k,actual[k])
sch=json.loads((p/'Numpad-V1.enet').read_text('utf-8-sig'))['components']
expected={(v['props']['Designator'],n):pin['net'] for v in sch.values() for n,pin in v['pinInfoMap'].items() if pin['net']}
real={(refs[k],n):v for (k,n),v in nets.items()}
print(len(expected),len(real),list(expected.items()-real.items())[:4])
assert len(set(real.values()))==115 and len(pos)==43 and set(actual)=={v['props']['Designator'] for v in sch.values()}
assert real==expected and len(holes)==25 and len(actual)==205 and len(paths)==1
assert all(math.dist(actual[k],v)<.002 for k,v in pos.items())
assert all(min(math.dist(h,[x,y,d]) for h in holes)<.002 for x,y,d in [(*u,4) for u in keys]+[(*u,2.8) for u in g['holes']])
assert all(actual[k][0]>=150-.01 for k in actual.keys()-pos.keys())
assert math.dist([v*.0254 for v in paths[0] if type(v)!=str],[v for x,y in out+[out[0]] for v in (x,-y)])<.002
print('PASS: phase 1 geometry and R6 net comparison only')