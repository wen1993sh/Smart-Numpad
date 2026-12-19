"""G2-R1 geometry sensitivity study. No routing, board or vendor CAM output."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
base = here/'inputs/2026-12-18'
r = base/'G2-R1'
with (base/'G2-R1.1/BOM.csv').open(encoding='utf-8-sig') as f:
    refs = defaultdict(list)
    for row in csv.DictReader(f):
        refs[row['封装UUID']].append(row['位号'])
enet = json.loads((r/'Numpad-V1.enet').read_text('utf-8-sig'))
nets = {c['props']['Designator']:{n:p['net'] for n,p in c['pinInfoMap'].items()}
        for c in enet['components'].values()}
pads, paste, holes = defaultdict(list), defaultdict(list), defaultdict(list)
seen = set()
for sheet in sorted((r/'Numpad-V1').rglob('*.esch2')):
    ids = []
    for line in sheet.read_text('utf8').splitlines():
        if not line.strip() or line.endswith('||'):
            continue
        h,p = map(json.loads,line.rstrip('|').split('||'))
        if h['type']=='DOCHEAD':
            uid = p['uuid']
            ids = refs[uid] if uid in refs and uid not in seen else []
            if ids:
                seen.add(uid)
        for k in ids:
            if h['type']=='PAD':
                pads[k].append(p)
            if h['type']=='FILL' and p['layerId'] in (7,12) and k in ('J1','MIC1','U3'):
                for path in (p['path'] if isinstance(p['path'][0],list) else [p['path']]):
                    if p['layerId']==7:
                        paste[k].append(path)
                    elif path[0]=='CIRCLE':
                        holes[k].append([v*.0254 for v in path[1:]])
assert seen==set(refs) and len(pads)==189
def rect(p):
    d=p['defaultPad']
    assert d['padType']=='RECT' and p['padAngle']%90==0
    w,h=d['width'],d['height']
    if p['padAngle']%180:
        w,h=h,w
    return [v*.0254 for v in (p['centerX'],p['centerY'],w,h)]
def coords(path):
    assert path[2]=='L'
    a=[v*.0254 for v in path[:2]+path[3:]]
    return list(zip(a[::2],a[1::2]))
report=[]
def log(s):
    report.append(s)
sel=sorted((k,p['num']) for k,ps in pads.items() for p in ps if p.get('hole')
           and p['plated'] and p['hole']['holeType']=='ROUND'
           and round(p['hole']['width']*.0254,4)==1.05)
assert sel==[('ENC1',n) for n in 'ABCDE']
log('189 refs. PTH D1.05: '+str(sel))
for p in pads['ENC1']:
    if p['num']!='6':
        continue
    w,l=sorted(round(p['hole'][v]*.0254,4) for v in ('width','height'))
    for delta in (0,-.08):
        # Centered rectangular tab inside capsule. No tilt or location error.
        W,L=w+delta,l+delta
        for length in (2.6,2.7):
            max_width=math.sqrt(W**2-max(0,length-L+W)**2)
            log(f'ENC1 slot {W:.2f}x{L:.2f}, tab length {length:.2f}: max centered width {max_width:.4f}')
assert len(holes['J1'])==2
for delta in (0,.05):
    # Circle/rectangle intersection by midpoint quadrature. Inspect all 16 SMT pads.
    for cx,cy,radius in holes['J1']:
        R=radius+.20+delta
        for p in pads['J1']:
            if p['num'][0] not in 'AB':
                continue
            x,y,w,h=rect(p)
            dx=w/10000
            loss=0
            for i in range(10000):
                t=x-w/2+(i+.5)*dx-cx
                if abs(t)<R:
                    dy=math.sqrt(R*R-t*t)
                    loss+=dx*max(0,min(y+h/2,cy+dy)-max(y-h/2,cy-dy))
            if loss>1e-8:
                n=p['num']
                log(f'J1 clearance radius {R:.3f}, {n} {nets["J1"][n]}: loss {loss:.5f} mm2 ({loss/(w*h):.2%})')
                assert nets['J1'][n] in ('GND','VBUS')
assert len(paste['U3'])==6 and len(paste['MIC1'])==4
for p in sorted(pads['U3'],key=lambda p:int(p['num'])):
    n=p['num']
    x,y,w,h=rect(p)
    m=p['topSolderExpansion']*.0254
    if int(n) in (9,10,11):
        assert p['topPasteExpansion'] < -3000
        windows=[]
        for path in paste['U3']:
            xs,ys=zip(*coords(path))
            if abs((max(xs)+min(xs))/2-x)<.001:
                assert max(abs(v-x) for v in xs)<=w/2+m+.00001
                assert max(abs(v-y) for v in ys)<=h/2+m+.00001
                windows.append((max(xs)-min(xs))*(max(ys)-min(ys)))
        assert len(windows)==2
        a=sum(windows)
        log(f'U3.{n} {nets["U3"][n]}: paste {a:.5f} mm2, relative to designed opening {a/((w+2*m)*(h+2*m)):.2%}, 1:1 {a/(w*h):.2%}')
cx,cy,radius=holes['MIC1'][0]
def radii(paths):
    # Include closest point on each straight polygon edge, not only vertices.
    ds=[]
    for path in paths:
        pts=coords(path)
        for (x,y),(u,v) in zip(pts,pts[1:]):
            a,b=u-x,v-y
            f=max(0,min(1,((cx-x)*a+(cy-y)*b)/(a*a+b*b)))
            ds.extend([math.hypot(x-cx,y-cy), math.hypot(x+f*a-cx,y+f*b-cy)])
    return min(ds),max(ds)
copper=[p['defaultPad']['path'] for p in pads['MIC1'] if p['num']=='3']
assert len(copper)==4
inner,outer=radii(copper)
pi,po=radii(paste['MIC1'])
for R in (radius,radius+.05):
    edge=max(inner,R+.2)
    log(f'MIC1 hole D{R*2:.3f}: residual radial copper {outer-edge:.4f}, paste inner margin to clearance {pi-edge:.4f}, paste-to-hole {pi-R:.4f}')
print('\n'.join(report))
