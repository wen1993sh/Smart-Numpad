"""Run with the official Alps ZIP as argument. No CAD redistribution."""
import csv,hashlib,math,re,sys,zipfile
from pathlib import Path
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='ca4c34866b952bfc3004e67ab1246b671ba9c0e8112bd40c9d6944e0ba524423'
s=zipfile.ZipFile(p).read('EC11E-05SW.STEP').decode('latin1')
D=dict(re.findall(r'#(\d+)\s*=\s*([^;]+);',s))
def refs(k):return re.findall(r'#(\d+)',D[k])
def xyz(k):return tuple(float(t) for t in D[k].split('(')[-1].split(')')[0].split(','))
edges=['1386','1394','1399','1433']
centres=[]
for e in edges:
    a,b,k=refs(e)
    assert D[k].startswith('CIRCLE')
    radius=float(D[k].split(',')[-1].split(')')[0])
    center=xyz(refs(refs(k)[0])[0])
    ends=[xyz(refs(i)[0]) for i in (a,b)]
    assert min(z[2] for z in ends)<center[2]<max(z[2] for z in ends)
    centres.append(center)
    assert abs(radius-.6)<1e-6
    print('edge',e,'arc',k,'center',*[round(n,6) for n in center],'R',round(radius,3))
axis=[sum(a)/4 for a in zip(*centres)]
for c in centres:
    assert abs(abs(c[0]-axis[0])-5.95)<1e-6 and abs(abs(c[1]-axis[1])-1.25)<1e-6
    assert all(abs(t[0]-axis[0])>5.95 for t in [xyz(refs(i)[0]) for i in refs(edges[centres.index(c)])[:2]])
outer=5.95+.6
print('Free arc outer span mm',2*outer)
for rev in ['G2-R3','G2-R4']:
    f=Path(__file__).resolve().parent.parent/rev/'Pads.csv'
    rows=[r for r in csv.reader(f.read_text('utf-8-sig').splitlines()) if r[1]=='ENC1' and r[2] in ('6','7')]
    assert len(rows)==2
    for r in rows:
        cx,cy,cl,cw,angle=map(float,r[3:8])
        length,width=map(float,r[10:12])
        assert angle==90 and r[8:10]==['OVAL','SLOT'] and abs(cx)==5.5 and abs(cy-.25)<.001
        straight=round(length-width,5)
        def xmax(y):
            return abs(cx)+math.sqrt((width/2)**2-max(0,y-straight/2)**2)
        print(rev,r[2],'straight',straight,'x at 1.25',round(xmax(1.25),5),
              'spring deflection per side',round(outer-xmax(1.25),5),
              'rings',round((cw-width)/2,3),round((cl-length)/2,3))
        if rev=='G2-R4':
            assert straight>=2.6 and xmax(1.3)>=6.25 and min(cw-width,cl-length)>.79
