from pathlib import Path
import json,math,csv,hashlib
q=Path(__file__).resolve().parent
p=q.parent.parent/'2026-12-19/G2-R6'
pcb=q.parents[3]/'Numpad-V1/pcb/PCB1.epcb2'
g=json.loads((q.parent.parent/'2026-12-20/Layout-D/Geometry.json').read_text('utf8'))
out,pos,keys=g['out'],g['pos'],g['keys']
for k,(x,y,l,r) in pos.items():
 if l==2 and r%180==0:pos[k][3]=(r+180)%360
moves=json.loads((q.parent.parent/'2026-12-20/Route-Power-USB-R2/Moves.json').read_text('utf8'))
assert set(moves)==set('CSYS CBAT C31 C42 Q11 TP7 TP8 TP9 TP10 R53'.split())
for k,xy_new in moves.items():pos[k][:2]=xy_new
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
assert actual['MIC1'][2:]==[2,180] and actual['CMIC1'][2]==actual['RMIC1'][2]==2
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
assert not any(json.loads(l.split('||')[0])['type'] in ('ARC','POUR','FILL','TRACK') for l in s)
base=json.loads((q.parent.parent/'2026-12-20/Layout-A/Geometry.json').read_text())
assert all(pos[k][:3]==moves.get(k,v[:2])+[v[2]] for k,v in base['pos'].items())
with (q.parent.parent/'2026-12-20/Layout-D/Placement.csv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f))[1:]
 assert len(rows)==205 and all(math.dist(actual[r[0]][:3],moves.get(r[0],list(map(float,r[1:3])))+[float(r[3])])<.0001 for r in rows)

assert math.dist([v*.0254 for v in paths[0] if type(v)!=str],[v for x,y in out+[out[0]] for v in (x,-y)])<.002
print('PASS: stage 4A geometry and R6 net comparison only')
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

b=q.parent.parent/'2026-12-20/Layout-D'
p=b.parents[1]/'2026-12-19/G2-R6'
g=json.loads((b/'Geometry.json').read_text('utf8'))
def rows(n):return list(csv.reader((p/(n+'.csv')).open(encoding='utf-8-sig')))[1:]
bom={r[0]:r for r in rows('BOM')}
for i in range(1,20):bom[f'LED{i:02}'][7]='3b4551a06cc74a44986bf55ca4208dda'
s=pcb.read_text('utf8').splitlines()
lib={}
for line in s:
 h,v=line.split('||',1);h=json.loads(h);v=json.loads(v.rstrip('|') or '{}')
 if h['type']=='DOCHEAD':t=lib.setdefault(v['uuid'],[])
 t.append((h['type'],v,h['id'] if 'id'in h else ''))
from shapely.geometry import box,Point
pos={r[0]:list(map(float,r[1:5])) for r in list(csv.reader((b/'Placement.csv').open(encoding='utf-8-sig')))[1:]}
def xy(k,u,v):
 x,y,l,r=actual[k];v=v if l==1 else -v;r=math.radians(r);c=round(math.cos(r));d=round(math.sin(r))
 return x+(u*c-v*d),y-u*d-v*c
def shape(k):
 pts=[]
 for z,v,i in lib[bom[k][7]]:
  if v.get('layerId')!=48 or 'path' not in v:continue
  for path in (v['path'] if z=='FILL' else [v['path']]):
   it=iter(path)
   for n in it:
    if n=='ARC':next(it);continue
    if n=='CIRCLE':break
    if type(n)!=str:pts.append(xy(k,n*.0254,next(it)*.0254))
 if not pts:print('missing',k);return Point(*pos[k][:2]).buffer(.7)
 x,y=zip(*pts);return box(min(x),min(y),max(x),max(y))
bb={k:shape(k) for k in pos if not k.startswith('TP')}
pp=[]
for k,(x,y,l,r) in pos.items():
 for z,v,i in lib[bom[k][7]]:
  if z!='PAD':continue
  u=v['centerX']*.0254;f=v['centerY']*.0254
  if 'width' not in v['defaultPad']:
   ar=[n*.0254 for n in v['defaultPad']['path'] if type(n)!=str];xs,ys=ar[::2],ar[1::2]
   pp.append((k,l,box(*xy(k,min(xs),min(ys)),*xy(k,max(xs),max(ys)))));continue
  dx=v['defaultPad']['width']*.0127;dy=v['defaultPad']['height']*.0127
  if v['padAngle']%180:dx,dy=dy,dx
  x1,y1=xy(k,u-dx,f-dy);x2,y2=xy(k,u+dx,f+dy)
  pp.append((k,0 if v.get('hole') and v['hole']['width'] else l,box(x1,y1,x2,y2)))

refs={v['parentId']:v['value'] for z,v,i in t if z=='ATTR' and v.get('key')=='Designator'}
nets={(refs[json.loads(i)[1]],str(json.loads(i)[2])):v['padNet'] for z,v,i in t if z=='PAD_NET'}
ps={}
for (k,l,h),v in zip(pp,[v for k in pos for z,v,i in lib[bom[k][7]] if z=='PAD']):
 n=str(v['num']);net=nets.get((k,n),'');key=k+'.'+n
 while key in ps:key+='a'
 ps[key]=(net,l,h)
import math
from shapely.geometry import LineString,Polygon
from shapely import STRtree
from collections import defaultdict
def at(key):return tuple(round(n,4) for n in ps[key][2].centroid.coords[0]) if type(key)==str else key
obs=[];tr=[];via=[]
def ob(k,net,l,h,tag='p'):obs.append((k,net,int(l),h,tag))
for k,(net,l,h) in ps.items():ob(k,net,l,h)
for k,z in g['zones'].items():
 ob(k,'',1 if k.startswith('K') else 0,Polygon(z),'z')
 if 'WIRE' in k:
  x,y=g['keys'][int(k[1:3])-1]
  ob(k+'M','',1,Polygon([(2*x-u,2*y-v) for u,v in z]),'z')
for x,y in g['keys']:ob('stem','',0,Point(x,y).buffer(2),'s')
for k in pos:
 for z,v,i in lib[bom[k][7]]:
  if v.get('layerId')!=12 or z!='FILL':continue
  pth=v['path'];pth=pth[0] if isinstance(pth[0],list) else pth
  if pth[0]=='CIRCLE':h=Point(*xy(k,pth[1]*.0254,pth[2]*.0254)).buffer(pth[3]*.0254)
  elif k.startswith('LED'):
   x,y=pos[k][:2];h=box(x-1.752,y-1.551,x+1.752,y+1.551)
  else:raise ValueError('unknown slot '+k)
  ob(k+'slot','',0,h,'s')
ob('edge','',0,Polygon(g['out']).boundary,'s')
base=len(obs)
def T(n,l,w,*pts):
 for a,b in zip(pts,pts[1:]):
  a,b=at(a),at(b)
  if math.dist(a,b)<.0001:continue
  tr.append([n,int(l),w,*a,*b]);ob('T'+str(len(tr)),n,l,LineString([a,b]).buffer(w/2),'t')
def V(n,x,y,d=.6,r=.3):
 via.append([n,x,y,r,d]);ob('V'+str(len(via)),n,0,Point(x,y).buffer(d/2),'v')
def verify():
 tree=STRtree([o[3] for o in obs]);bad=[]
 for i,(k,n,l,h,tag) in enumerate(obs[base:],base):
  for j in tree.query(h.buffer(.35)):
   if j>=i:continue
   a,b,c,o,t=obs[j]
   if l*c and l!=c:continue
   if n==b and not(tag=='v' and t in 'pv'):continue
   gap=h.distance(o);lim=.002 if t=='z' else .30 if t=='s' else .046 if n==b else .1524
   if gap<lim-1e-5:bad.append((k,n,a,b,round(gap,3)))
 print('lines/vias/issues',len(tr),len(via),len(bad),bad[:35])
 assert not bad, bad[:5]
def groups(n):
 ids=[i for i,o in enumerate(obs)if o[1]==n];tree=STRtree([o[3] for o in obs]);par={i:i for i in ids}
 def root(i):
  while i!=par[i]:i=par[i]
  return i
 for i in ids:
  a,b,c,h,t=obs[i]
  for j in tree.query(h,predicate='intersects'):
   if j<i and j in par and (not c*obs[j][2] or c==obs[j][2]):par[root(j)]=root(i)
 r=defaultdict(list)
 for i in ids:r[root(i)].append(i)
 return sorted(r.values(),key=len,reverse=True)
for z,v,i in t:
 if not v:continue
 if z=='LINE':
  n=v['netName'];T(n,v['layerId'],v['width']*.0254,(v['startX']*.0254,-v['startY']*.0254),(v['endX']*.0254,-v['endY']*.0254))
 if z=='VIA':V(v['netName'],v['centerX']*.0254,-v['centerY']*.0254,v['viaDiameter']*.0254,v['holeDiameter']*.0254)
verify()
# Compare the saved board, the native DRC snapshot and the R6 netlist.
drc=json.loads((q/'ReopenedDRC.json').read_text('utf8'))
assert [r['name'] for r in drc]==['Clearance Error in the same footprint','Connection Error']
issues=[e for block in drc[0]['list'] for e in block['list']]
assert {e['obj1']['suffix'].split()[-1] for e in issues}=={'U3_10','U3_9','J1_B1','J1_B12'} and len(issues)==4
strict=json.loads((q/'StrictDRC.json').read_text('utf8'))
assert strict['transport_ok'] and strict['passed'] is False
assert strict['detail']['totalCount']==len(issues)+sum(len(b['list'])for b in drc[1]['list'])
assert sum(e['errorType']=='Safe Spacing' for e in strict['detail']['violations'])==4
missing={b['name'] for b in drc[1]['list']}
allnets=set(real.values())
routed={a[0] for a in tr}
assert (allnets-missing)<=routed and routed<=allnets
assert len(allnets)==115 and len(missing)==15
assert min(a[2] for a in tr)>=.15999
assert all(a[0] in routed and a[3]>=.29999 and a[4]>=.59999 for a in via)
assert not any(h.intersects(Polygon(z)) for name,z in g['zones'].items()
               for k,l,h in pp if l!=2 or not name.startswith('K'))
for n in ('TEMP_S','UV_IN','UV_REF'):
 for k in ('L1','L2','U3','U4','R41','R42','R31','R32'):
  assert all(not h.intersects(bb[k]) for _,net,_,h,_ in obs[base:] if net==n)
for n in sorted(allnets):
 assert (len(groups(n))>1)==(n in missing),n
print('Closed nets',len(allnets-missing),'open nets',len(missing),'DRC connection entries',sum(len(b['list'])for b in drc[1]['list']))
print('GND copper groups before pours',len(groups('GND')))
def usb(n):
 x,y=[v[1:3] for v in via if v[0]==n][0]
 assert sum(v[0] in (n,'USB_'+n) for v in via)==1
 gap=min(math.dist((x,y),v[1:3]) for v in via if v[0]=='GND')
 assert gap<=1
 lines=[v for v in tr if v[0] in (n,'USB_'+n)]
 assert all(abs(a[2]-.2)<.00001 for a in lines)
 bottom=sum(math.dist(a[3:5],a[5:]) for a in lines if a[1]==2)
 top=sum(math.dist(a[3:5],a[5:]) for a in lines if a[1]==1)
 print(n,'top tree',round(top,5),'bottom path',round(bottom,5),'GND via',round(gap,4))
 return bottom
assert abs(usb('DP')-usb('DM'))<.01
for n,x,y in [('BAT',46.31,20.79),('SYS',40.01,21.505),('SYS',58.48,13.745)]:
 assert sum(v[0]==n and math.dist(v[1:3],(x,y))<1 for v in via)==6
digest=hashlib.sha256(pcb.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
print('PCB SHA256 (LF)',digest)
assert digest=='dac614c48e451687a80ee28eaebe114a59e86bc0e526869751c46144cb265a08','PCB changed, regenerate DRC and compare snapshots'

score=json.loads((q/'Score.json').read_text('utf8'))
m=score['metrics']
assert m['total_lines']-m['layer_distribution']['Layer_0']['count']==len(tr)
assert m['component_passthrough_count']==1 and all(m[k]==0 for k in ['non_45_segment_count','dangling_stub_count','via_in_pad_count','bends_acute_foldback_count'])
flag=score['violations_sample']['component_passthroughs'][0]
assert (flag['component'],flag['net'])==('U1','GND')
for n,count in [('TEMP_S',2),('BAT_SENSE',0),('UV_IN',0),('UV_REF',1),('ADC_DIV',0)]:
 vs=[a for a in via if a[0]==n]
 near=[min(math.dist(a[1:3],b[1:3])for b in via if b[0]=='GND') for a in vs]
 assert len(vs)==count and all(d<=1 for d in near)
 print(n,round(sum(math.dist(t[3:5],t[5:])for t in tr if t[0]==n),3),'mm, vias',count,'GND',list(map(lambda x:round(x,3),near)))
for k in moves:
 for a,n,l,h,tg in obs[:base]:
  if not a.startswith(k+'.'):continue
  for b,f,r,o,tag in obs[:base]:
   if tag=='p' and not b.startswith(k+'.') and (not r*l or r==l) and n!=f:assert h.distance(o)>=.15239,(a,b)
print('Stage 4A snapshot consistent. Full-board DRC still failed.')
# Review-19 §7.2. Compare copper envelopes against layer-48 bounds,
# excluding the relevant pad boxes for same-net fanouts.
for k,n in [('C31','EN_3V3'),('C32','EN_3V3'),('C41','EN_LED'),('J3','CHG_EN2'),
            ('Q2','BAT_SENSE'),('Q10','TEMP_S'),('R63','BAT_SENSE'),('R69','BQ_EN'),
            ('RT1','ADC_DIV'),('RT1','BAT_SENSE'),('RT2','3V3'),('Q4','LED_OEN'),
            ('Q7','BAT_SENSE'),('Q8','PACK_ID'),('Q11','CE_MID'),('R70','TEMP_S'),
            ('U7','3V3'),('U8','SYS')]:
    mask=bb[k]
    for key,(net,layer,pad) in ps.items():
        if net==n and key.startswith(k+'.'):mask=mask.difference(pad)
    assert any(a[0]==n for a in tr)
    assert not any(net==n and layer in (0,actual[k][2]) and h.intersects(mask)
                   for _,net,layer,h,_ in obs[base:]),(k,n)
print('Review-19 body checks OK, including U7 twice flagged on baseline')
# Repeat the connectivity check with round test points.
for i,(a,n,l,h,tg) in enumerate(obs[:base]):
    if a.startswith('TP') and tg=='p':
        obs[i]=a,n,l,h.centroid.buffer((h.bounds[2]-h.bounds[0])/2),tg
for n in sorted(allnets):
    assert (len(groups(n))>1)==(n in missing),n
print('Round TP connectivity matches native open net set')

previous=q.parent.parent/'2026-12-20/Route-Power-USB-R1'
assert {k:v for k,v in moves.items() if k!='R53'}==json.loads((previous/'Moves.json').read_text('utf8'))
assert moves['R53']==[44,25.84]
def count_open(data):return {b['name']:len(b['list']) for b in data[1]['list']}
prior=count_open(json.loads((q.parent.parent/'2026-12-20/Route-Power-USB-R2/ReopenedDRC.json').read_text('utf8')))
assert missing==set('BOOT COL0 COL1 COL2 COL3 EN ENC_A ENC_B GND RGB_DATA ROW0 ROW1 ROW2 UART_RX UART_TX'.split())
assert all(prior[n]>=v for n,v in count_open(drc).items())
assert len(groups('GND'))==106
guard=next(gp for gp in groups('GND') if any(obs[i][0]=='C52.2' for i in gp))
ground_pts=[obs[i][3].centroid for i in guard if obs[i][4]=='v']
assert all(min(pt.distance(Point(x,y))for pt in ground_pts)<.001 for x,y in [(44.47,26.93),(46.64,27.12),(46.56,33.42)])
ref=[h for _,n,l,h,t in obs[base:] if n=='UV_REF' and l!=1]
gap=min(h.distance(ps['U6.6'][2])for h in ref)
assert gap>.59
print('UV_REF to U6.6 trace edge / pad edge, pad-to-pad',round(gap,4),round(ps['U6.5'][2].distance(ps['U6.6'][2]),4))
print('Guard via count',len(ground_pts))
for key in ['Q11','R53']:
 print(key,'nearest body',min((round(h.distance(bb[key]),4),k)for k,h in bb.items() if k!=key and actual[k][2]==actual[key][2]))
