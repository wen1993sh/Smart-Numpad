"""Read G2-R1 embedded geometry. Units mm. No PCB or CAM simulation."""
from pathlib import Path
import csv, json, math, itertools

root = Path(__file__).resolve().parent/'inputs/2026-12-18'
with (root/'G2-R1.1/BOM.csv').open(encoding='utf-8-sig') as f:
    refs = {r['封装UUID']:r['位号'] for r in csv.DictReader(f)
            if r['位号'] in {'J1','ENC1','U3','MIC1'}}
pads = {ref:{} for ref in refs.values()}
circles = {'J1':[], 'MIC1':[]}
def mm(x):
    return x*.0254
for sheet in (root/'G2-R1/Numpad-V1').rglob('*.esch2'):
    ref = None
    for line in sheet.read_text('utf8').splitlines():
        if not line.strip() or line.endswith('||'):
            continue
        head,x = map(json.loads,line.rstrip('|').split('||'))
        if head['type']=='DOCHEAD':
            ref = refs.get(x['uuid'])
        if ref and head['type']=='PAD':
            pads[ref].setdefault(x['num'],[]).append(x)
        if ref in circles and head['type']=='FILL' and x['layerId']==12:
            for p in (x['path'] if isinstance(x['path'][0],list) else [x['path']]):
                if p[0]=='CIRCLE':
                    circles[ref].append(tuple(map(mm,p[1:])))
def box(p, mask=False):
    d = p['defaultPad']
    assert d['padType']=='RECT' and not p['padAngle']%90
    w,h = d['width'],d['height']
    if p['padAngle']%180:
        w,h = h,w
    m = p['topSolderExpansion'] if mask else 0
    return tuple(map(mm,(p['centerX'],p['centerY'],w/2+m,h/2+m)))
def gap(a,b):
    return math.hypot(*(max(0,abs(a[i]-b[i])-a[i+2]-b[i+2]) for i in (0,1)))
for ref,nums in [('J1','1234'),('ENC1','67')]:
    for n in nums:
        p = pads[ref][n][0]
        assert p['plated'] and p['hole']['holeType']=='SLOT'
        w,l = sorted(round(mm(p['hole'][k]),3) for k in ('width','height'))
        a,b = sorted(round(mm(p['defaultPad'][k]),3) for k in ('width','height'))
        print(f'{ref}.{n} slot {w:.3f} x {l:.3f}, L/W {l/w:.3f}, nominal minimum ring {min(a-w,b-l)/2:.3f}')
for n in 'ABCDE':
    p = pads['ENC1'][n][0]
    assert p['plated'] and round(mm(p['hole']['width']),3)==1.05
print('ENC1 signal hole standard range %.3f to %.3f'%(1.05-.08,1.05+.13))
assert len(circles['J1'])==2 and len(circles['MIC1'])==1
for x,y,r in circles['J1']:
    dist,n=min((gap((x,y,0,0),box(v[0]))-r,n) for n,v in pads['J1'].items() if n[0] in 'AB')
    print(f'J1 NPTH x={x:.3f} nearest signal row pad {n}, clearance {dist:.4f}')
for mask in (False,True):
    d,n,m = min((gap(box(v[0],mask),box(w[0],mask)),n,m)
                for (n,v),(m,w) in itertools.combinations(pads['U3'].items(),2))
    print(f'U3 mask={mask} minimum gap {d:.4f} ({n},{m})')
x,y,r=circles['MIC1'][0]
def segment_distance(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
edges=[]
for p in pads['MIC1']['3']:
    path=p['defaultPad']['path']
    assert path[2]=='L'
    z=list(map(mm,path[:2]+path[3:]))
    pts=list(zip(z[::2],z[1::2]))
    edges.extend(zip(pts,pts[1:]))
dist=min(segment_distance(a,b) for a,b in edges)
print(f'MIC1 NPTH D={2*r:.3f}, minimum ring clearance {dist-r:.4f}, D+0.10 concentric {dist-r-.05:.4f}')
