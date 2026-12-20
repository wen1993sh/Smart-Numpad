from pathlib import Path
import csv,json,re
b=Path(__file__).resolve().parent
p=b.parents[1]/'2026-12-19/G2-R6'
g=json.loads((b/'Geometry.json').read_text('utf8'))
def rows(n):return list(csv.reader((p/(n+'.csv')).open(encoding='utf-8-sig')))[1:]
bom={r[0]:r for r in rows('BOM')}
for i in range(1,20):bom[f'LED{i:02}'][7]='3b4551a06cc74a44986bf55ca4208dda'
pads=rows('Pads')
s=((b.parents[3]/'Numpad-V1/pcb/PCB1.epcb2')).read_text('utf8').splitlines()
lib={}
for line in s:
 h,v=line.split('||',1);h=json.loads(h);v=json.loads(v.rstrip('|') or '{}')
 if h['type']=='DOCHEAD':t=lib.setdefault(v['uuid'],[])
 t.append((h['type'],v,h['id'] if 'id'in h else ''))
import math,itertools
from shapely.geometry import box,Point
pos={r[0]:list(map(float,r[1:5])) for r in list(csv.reader((b/'Placement.csv').open(encoding='utf-8-sig')))[1:]}
def xy(k,u,v):
 x,y,l,r=pos[k];r=math.radians(r);c=round(math.cos(r));d=round(math.sin(r))
 return x+(u*c-v*d)*(1 if l==1 else -1),y-u*d-v*c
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
for k,l,h in pp:
 for j,m,o in pp:
  if j>k and (not l*m or m==l) and abs(pos[k][0]-pos[j][0])<24:
   assert h.distance(o)>=.14,(k,j)
 for j,v in bb.items():
  if k!=j and l in [0,pos[j][2]]:assert not h.intersects(v),(k,j)
for k,j in itertools.combinations(bb,2):
 if pos[k][2]==pos[j][2]:assert bb[k].distance(bb[j])>=.18,(k,j)
print(len(pp),'pad envelopes checked')
from PIL import Image,ImageDraw,ImageFont
bg='#edf1f4';ink='#142f40';gold='#f3c567';white='#f7fafb'
im=Image.new('RGB',(2640,1810),bg);d=ImageDraw.Draw(im)
def txt(x,y,s,size,col=ink,anchor='mm'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size),fill=col,anchor=anchor)
txt(80,61,'SMART NUMPAD    /    PCB V1.8     •     R6',43,anchor='lm')
txt(2550,61,'LAYOUT D     /     205 位     ·     未布线     ·     待确认',34,anchor='rm')
for side in (1,2):
 ox=45 if side==1 else 1350
 def pt(x,y):return (ox+10*(x if side==1 else 127-x),183+y*10)
 def rect(x,y,u,v,fill,outline=None,r=3):
  x,y=pt(x,y);u,v=pt(u,v);d.rounded_rectangle((min(x,u),min(y,v),max(x,u),max(y,v)),r,fill,outline,2)
 def dot(x,y,r,fill):
  x,y=pt(x,y);r*=10;d.ellipse((x-r,y-r,x+r,y+r),fill)
 txt(ox+640,143,'01    正面   /   轴体与接口' if side==1 else '02    背面   /   左右翻转',32)
 d.polygon([pt(*u)for u in g['out']],'#10544e',outline='#113e3c',width=4)
 for name,pts in g['zones'].items():
  if side==2 and name.startswith('K'):continue
  d.line([pt(*u) for u in pts+[pts[0]]],'#eb9081',3)
 for x,y in g['holes']:dot(x,y,2.55,'#759c8f');dot(x,y,1.4,bg)
 for i,(x,y) in enumerate(g['keys'],1):
  if side==1:
   u=18.4 if i in (17,18) else 8.9;v=18.4 if i==16 else 8.9
   rect(x-u,y-v,x+u,y+v,None,'#6ea296',9)
   txt(*pt(x,y-7),f'K{i:02}',17,white)
  dot(x,y,2,bg)
  for dx,dy in [(2.54,-5.08),(-3.81,-2.54)]:dot(x+dx,y+dy,1.5,bg)
  rect(x-1.75,y+3.53,x+1.75,y+6.63,'#efe4bc')
 for k,l,h in pp:
  if l in [side,0]:
   rect(*h.bounds,gold,r=2)
   if not l:dot(h.centroid.x,h.centroid.y,.48,'#1d3440')
 for k,o in bb.items():
  x,y,l,r=pos[k]
  if l!=side:continue
  fill='#182632'
  if k.startswith('C'):fill='#c89564'
  if k.startswith('LED'):fill='#f9f4df'
  if k in ('J1','ENC1','U1','MIC1','SWP'):fill='#b6c4cd'
  if k in ('J2','J3'):fill='#e9ebdf'
  if re.fullmatch('K..',k):
   rect(x-5.45,y-.95,x+.2,y+2.9,fill)
   rect(x-.4,y-2.9,x+5.45,y+1,fill)
  else:rect(*o.bounds,fill,'#233b42' if k.startswith(('J','U','L')) else None)
  if re.fullmatch('K..',k):
   dot(x+3.175,y-1.27,1.25,'#6e522e');dot(x-3.175,y+1.27,1.25,'#6e522e')
  if k=='U1':
   rect(3.5,12.9,10,30.9,'#1f3548')
   d.line([pt(x,y)for x,y in [(9,15),(5,15),(5,18),(9,18),(9,21),(5,21),(5,24),(9,24),(9,27),(5,27)]],gold,4)
   txt(*pt(19.5,21),'ESP32-S3',25);txt(*pt(19.5,24),'U1',21)
  if k=='ENC1':dot(x,y,4.2,'#536472');dot(x,y,3,'#ced6da')
  if k=='J3':
   for i in range(8):dot(37,15.61+i*2.54,.66,'#263d42')
  if k in ('U2','U3','U4','U5','U6','U7','U8','L1','L2'):txt(*pt(x,y),k,12,white)
 if side==1:
  dot(19.214,6.6,.65,gold);dot(19.214,6.6,.3,bg)
  txt(*pt(19.2,4.3),'PORT',15,white)
  for k,pair in g['stabilizers'].items():
   for x,y in pair:
    dot(x,y,2.55,'#ff9461');dot(x,y,2.15,'#15333d')
    for dx,dy in [(1.4,0),(0,1.4)]:d.line([pt(x-dx,y-dy),pt(x+dx,y+dy)],'#ffb687',4)
  dot(9,87,1.6,'#ff9461')
  txt(*pt(24,87),'卫星轴中心',29)
  txt(*pt(22,92),'3 组  /  2U',26)
  rect(35,9,83,40,None,'#a0ded4',8)
  txt(*pt(61,20),'IPS   48 × 31',28,white);txt(*pt(61,25),'左侧排针   J3',23,white)
  txt(*pt(29,13),'USB-C',18,white);txt(*pt(28,21),'SW8  /  J2',17,white)
  txt(*pt(103,24),'EC11',20,white)
  for x,y,label in [(22,65,'左侧电池仓'),(22,70,'板外预留')]:txt(*pt(x,y),label,25)
 else:
  dot(19.214,6.6,.65,gold);dot(19.214,6.6,.3,bg)
  for x,y,s1 in [(57,4.7,'POWER'),(77,25,'U8'),(20,4.3,'MIC1'),(48,36,'RGB')]:txt(*pt(x,y),s1,15,white)
d.line((80,1675,2560,1675),'#b8c9cb',2)
txt(80,1730,'板框 113 × 142 mm    /    正面 33 位（含 22 个测试点）   ·   背面 172 位    /    珊瑚色线为禁布边界，非生产图',31,anchor='lm')
im.save(b/'Preview.png')

from shapely.geometry import Polygon
for name,z in g['zones'].items():
 assert not any(h.intersects(Polygon(z)) for k,l,h in pp if l!=2 or not name.startswith('K')),name
print('No pad box intersects applicable regions')
