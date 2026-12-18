import json,csv,collections
from pathlib import Path
r=Path(__file__).resolve().parent
d=r/'inputs/2026-12-18/V1.8'
rows=list(csv.reader((d/'BOM.csv').read_text('utf-8-sig').splitlines()))[1:]
pads=collections.defaultdict(list)
for f in (d/'Numpad-V1').rglob('*.esch2'):
 for line in f.read_text('utf8').splitlines():
  if '"type":"DOCHEAD"' in line:u=json.loads(line.split('||')[1].rstrip('|'))['uuid']
  if '"type":"PAD"' not in line:continue
  x=json.loads(line.split('||')[1].rstrip('|'))
  p=x['defaultPad']
  if p['padType']=='POLYGON':
   coords=[v for v in p['path'] if isinstance(v,(float,int))]
   if coords and all(isinstance(v,(float,int)) or v=='L' for v in p['path']):
    for i,k in enumerate(('width','height')):p[k]=max(coords[i::2])-min(coords[i::2])
  pads[u].append((x['num'],*(round(z*.0254,3) if z is not None else '' for z in (x['centerX'],x['centerY'],p.get('width'),p.get('height'))),x['padAngle'],p['padType']))

def write(name,data):
 with (r/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(data)
groups=list(csv.reader((r/'G2-V1.8.csv').read_text('utf-8-sig').splitlines()))[1:]
assert len(groups)==43 and sum(int(g[4]) for g in groups)==167
pinmap={c['props']['Designator']:c for c in json.loads((d/'Numpad-V1.enet').read_text('utf8'))['components'].values()}
table=[['编号','位号组','焊盘','X_mm','Y_mm','原始宽_mm','原始高_mm','角度','形状']]
for g in groups:
 pts=set(pads[g[3]])
 for ref in g[5].split():
  c=pinmap[ref]
  assert c['props']['Footprint']==g[3] and c['props']['Supplier Part']==g[1]
  assert set(c['pinInfoMap'])<=set(x[0] for x in pts),ref
 for pt in sorted(pts,key=str):table.append([g[1],g[5],*pt])
write('G2-Pads.csv',table)
res={x[0]:float(x[2].rstrip('k')) for x in rows if x[0] in 'R31 R32 R41 R42 RSET RILIM R66'.split()}
v=[['工况','最小','典型','最大','单位']]
for n,hi,lo,refs in [('U3 PFM VIN>=3V','R31','R32',[.792,.800,.824]),('U4 PWM','R41','R42',[.580,.595,.610])]:
 v.append([n,*[round(u*(1+res[hi]*(1+t)/res[lo]/(1-t)),4) for u,t in zip(refs,[-.01,0,.01])],'V'])
for n,k,factors in [('ISET programming','RSET',[797,890,975]),('ILIM backup','RILIM',[1330,1525,1720])]:
 v.append([n,*[round(a/res[k]/(1+t),2) for a,t in zip(factors,[.01,0,-.01])],'mA'])
write('G2-Corners.csv',v)
print(len(groups),len(table)-1,v[1:])