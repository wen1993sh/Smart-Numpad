"""Run with Python 3.10+ in the repository. No source edits."""
from pathlib import Path
import csv,json,hashlib,re
from collections import defaultdict

root=Path(__file__).resolve().parent
def read(p):
    return (root/p).read_text('utf-8-sig')
def obj(p):
    return json.loads(read(p))
def components(p):
    return {x['props']['Designator']:x for x in obj(p)['components'].values()}
old=components('../G2-R3/Numpad-V1.enet')
now=components('Numpad-V1.enet')
assert old.keys()==now.keys() and len(now)==189
changed={k for k in now if now[k]!=old[k]}
assert changed=={'ENC1'}
for k in sorted(changed):
    for c in (old[k],now[k]):
        c['props']={i:v for i,v in c['props'].items() if i not in ('Footprint','Footprint Name','FootprintName')}
    assert old[k]==now[k]
endpoints={k+'-'+n:p['net'] for k,c in now.items() for n,p in c['pinInfoMap'].items() if p['net']}
prot={}
for group in re.findall(r'(?ms)^\(\n(.*?)^\)',read('Protel.net')):
    net,*pins=group.strip().splitlines()
    for pin in pins:
        key=pin.split()[0]
        assert key not in prot
        prot[key]=net.strip()
assert prot==endpoints and len(prot)==510 and len(set(prot.values()))==107
print('189 references, only ENC1 changed. 510 endpoints / 107 nets unchanged.')
bom={r[0]:r for r in list(csv.reader(read('BOM.csv').splitlines()))[1:]}
native={}
with (root/'BOM-client-UTF16.tsv').open(encoding='utf16') as f:
    for row in csv.DictReader(f,delimiter='\t'):
        for k in row['Designator'].split(','):
            native[k.strip()]=row
assert native.keys()==bom.keys()==now.keys()
for k in changed:
    r=native[k]
    assert [r['Manufacturer Part'],r['Supplier Part'],r['Footprint']]==bom[k][3:6],k
    assert bom[k][7]==components('Numpad-V1.enet')[k]['props']['Footprint']
ids={bom[k][7]:k for k in ['J1','MIC1','U3','ENC1','J2','ESD2','Q9']}
base={r[0]:r for r in list(csv.reader(read('../G2-R3/BOM.csv').splitlines()))[1:]}
full=components('Numpad-V1.enet')
assert set(bom)==set(base) and len(bom)==189
for k,row in bom.items():
    for i,v in enumerate(row):
        if k not in changed or i not in (5,6,7):
            assert v==base[k][i],(k,i)
    if not k.startswith('TP'):
        assert row[7]==full[k]['props']['Footprint'],k
        assert row[3:5]==[native[k]['Manufacturer Part'],native[k]['Supplier Part']],k
assert sum(len(v['pinInfoMap']) for v in full.values())==527
assert sum(bool(v[13]) for v in bom.values())==9
assert bom['MIC1'][10]=='用户确认停产余料，标准型SMT，下单复核'
assert obj('Numpad-V1.enet')['designRule']==obj('../G2-R3/Numpad-V1.enet')['designRule']

pads=defaultdict(dict)
fills=defaultdict(list)
for v in obj('Validate.json'):
    f=root/'Numpad-V1/sch/Schematic1'/v['file']
    assert hashlib.sha256(f.read_bytes()).hexdigest().upper()==v['sha256']
    assert v['summary']['error']==v['summary']['warning']==0
    k=None
    for line in f.read_text('utf8').splitlines():
        if not line.strip() or line.endswith('||'):continue
        h,x=map(json.loads,line.rstrip('|').split('||'))
        if h['type']=='DOCHEAD': k=ids.get(x['uuid'])
        if k and h['type']=='PAD':pads[k].setdefault(x['num'],[]).append(x)
        if k and h['type']=='FILL' and x['layerId']==7:fills[k].append(x)
def mm(z):return round(z*.0254,3)
for k,n in [('J1',20),('ENC1',7),('U3',15),('MIC1',6)]:
    assert len(pads[k])==n
for n in '1234':
    p=pads['J1'][n][0]
    assert p['plated'] and p['relativeAngle']==90
    assert [mm(p[y][z]) for y in ['hole','defaultPad'] for z in ['width','height']]==([1.7,.6,1,2.1] if n in '12' else [1.4,.6,1,1.8])
for n,x in zip('ACBDE',[-2.5,0,2.5,-2.5,2.5]):
    p=pads['ENC1'][n][0]
    assert mm(p['centerX'])==x and mm(p['hole']['width'])==1.05
for n in '12456':
    p=pads['MIC1'][n][0]
    assert [mm(p['defaultPad'][z]+2*p['topPasteExpansion']) for z in ('width','height')]==[ .500,.422]
assert len(pads['MIC1']['3'])==len(fills['MIC1'])==4
assert len(fills['U3'])==6
for n in range(1,16):
    p=pads['U3'][str(n)][0]
    assert mm(p['topSolderExpansion'])==(-.05 if 7<=n<=13 else .05)
    assert (p['topPasteExpansion'] < -3000)==(9<=n<=11)
for n in '1234':
    p=pads['J2'][n][0]
    assert mm(p['hole']['width'])==mm(p['hole']['height'])==1.0 and p['plated']
    assert mm(p['centerX'])==(int(n)-2.5)*2.5
for n in '12':
    p=pads['ESD2'][n][0]
    assert mm(p['centerX'])==(-.35 if n=='1' else .35)
    assert [mm(p['defaultPad'][d]) for d in ('width','height')]==[.30,.50]
assert len({bom[k][7] for k in ['Q9']})==1
assert len(obj('Save.json'))==len(obj('Validate.json'))==7
assert all(ok and not s['overlaps'] and not s['uncheckedComponents'] for _,ok,s in obj('Save.json'))
ev=[(t['rule'],t['type'],x['name'],x['primitiveId']) for t in obj('ERC.json')['items'] for x in t['primitives']]
assert ev==[(r[1],r[2],r[3],r[5]) for r in list(csv.reader(read('ERC-disposition.csv').splitlines()))[1:]]
assert len(ev)==170 and sum(e[1]=='warn' for e in ev)==135 and sum(e[:2]==('Ground-IN','error') for e in ev)==35
print('Seven pages saved, no overlap. Native BOM checked. J1, ENC1, MIC1, U3, J2 and ESD geometry spot checks passed.')
print('ERC gate false: Ground-IN group (35 objects), 135 warning objects. No PCB DRC or manufacturing approval.')

def violations(report):
    return {(t['type'],t['rule'],p['primitiveId'],p['name']) for t in report['items'] for p in t['primitives']}
prior=violations(obj('../G2-R3/ERC.json'))
current=violations(obj('ERC.json'))
assert current==prior and obj('ERC.json')==obj('../G2-R3/ERC.json')
assert bom['ENC1'][5]=='EC11E15244G1_ALPS_R4'
for n,x in [('6',5.5),('7',-5.5)]:
    pad=pads['ENC1'][n][0]
    assert pad['plated'] and pad['padAngle']==90 and pad['relativeAngle']==0
    assert (mm(pad['centerX']),mm(pad['centerY']))==(x,.25)
    assert [mm(pad[k][v]) for k in ('hole','defaultPad') for v in ('width','height')]==[4.1,1.5,5.1,2.3]
print('R4 ENC1 slot pair verified. Identical R3 ERC findings.')
def net(ref,pin):
    return full[ref]['pinInfoMap'][pin]['net']
def table(name):
    return list(csv.reader(read('../../2026-12-18/V1.8/'+name+'-check.csv').splitlines()))[1:]
gpio=table('GPIO')
assert len(gpio)==len({x[1] for x in gpio})==len({x[0] for x in gpio})==30
for number,pad,expected,actual in gpio:
    assert net('U1',pad)==expected==actual,(number,pad)
matrix=table('Matrix')
assert len(matrix)==len({(x[1],x[5]) for x in matrix})==20
for key,col,sw,kd,d,row in matrix:
    ref,i,j=('ENC1','D','E') if sw=='ENC1.D/E' else (sw,'1','2')
    assert net(ref,i)==col and net(ref,j)==net(d,'2')==kd and net(d,'1')==row,key
assert [net('J2',str(i)) for i in range(1,5)]==['BAT','TS','GND','PACK_ID']
print('30 GPIO and 20 switch/diode paths match V1.8 tables. J2 pin order OK.')

p=full['Q9']['props']
assert all(p[k]=='AO3400A' for k in ['Name','Value','Manufacturer Part','DeviceName'])
assert p['Manufacturer']==bom['Q9'][11]=='Alpha & Omega Semiconductor'
assert p['Supplier Part']=='C20917'
assert all(bom[k][4]=='C727149' for k in ('Q1','Q3','Q4','Q7','Q8'))
print('Q9 AOS AO3400A C20917, 5 remaining C727149 verified.')

for n,x,y in [('1',1.2,-.95),('2',1.2,.95),('3',-1.2,0)]:
    pad=pads['Q9'][n][0]
    assert (mm(pad['centerX']),mm(pad['centerY']))==(x,y)
    assert all(mm(pad['defaultPad'][d])==.8 for d in ('width','height'))
print('Q9 AOS PO-00001 N land pattern OK')

assembly=list(csv.reader(read('Assembly.csv').splitlines()))[1:]
assert len(assembly)==217
assert [x[2:4] for x in assembly if x[0]=='Q9']==[['AO3400A','AO3400A']]
assert all(x[1] in full for x in assembly if x[1] not in ('','-'))
print('217 assembly rows checked against electrical references.')
