"""Build isolated G2 candidate from immutable V1.8. Target must not exist."""
from pathlib import Path
import csv, hashlib, json, shutil, sys, math

base = Path(__file__).resolve().parent / 'inputs/2026-12-18/V1.8'
dest = Path(sys.argv[1]).resolve()
names = dict(J1='USB4105_GF_A_GCT_G2', ENC1='EC11E15244G1_ALPS_G2')
if '--masks' in sys.argv:
    names.update(MIC1='ICS43434_D060_G2', U3='TPS63070_RNM0015A_G2')
rows = list(csv.reader((base/'BOM.csv').read_text('utf-8-sig').splitlines()))[1:]
refs = {r[7]: r[0] for r in rows if r[0] in names}
assert len(refs) == len(names)
shutil.copytree(base/'Numpad-V1', dest)
def mil(mm):
    return round(mm / .0254, 5)
def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':'))
def change(ref, x):
    p, n = x['defaultPad'], x['num']
    if ref == 'J1' and n in ('1','2','3','4'):
        assert x['relativeAngle']==90 and x['hole']['holeType']=='SLOT'
        x['hole'].update(width=mil(1.7 if n in '12' else 1.4), height=mil(.6))
        p.update(width=mil(1), height=mil(2.1 if n in '12' else 1.8))
    if ref == 'ENC1' and n in 'ABCDE':
        x['hole'].update(width=mil(1.05),height=mil(1.05))
        x['centerX'] = mil({'A':-2.5,'B':2.5,'C':0,'D':-2.5,'E':2.5}[n])
    return []

seen = set()
for file in dest.rglob('*.esch2'):
    s = file.read_text('utf8')
    ids = [u for u in refs if u in s]
    if not ids:
        continue
    for u in ids:
        ref = refs[u]
        assert ref not in seen
        seen.add(ref)
        uid = hashlib.sha256(('SmartNumpad/'+names[ref]).encode()).hexdigest()[:16]
        old = next(json.loads(l.split('||')[1].rstrip('|'))['title'] for l in s.splitlines()
                   if '"type":"META"' in l and u+'|' in l) if ref!='MIC1' else 'MIC-SMD_6P-L3.5-W2.7-P0.90-BL_NP_D060'
        s = s.replace(old,names[ref]).replace(u,uid).replace(uid+'|',u+'|')
        assert s.count(uid)==3 and s.count(u+'|')==(0 if ref=='MIC1' else 2)
        out, active, extra = [], False, []
        for line in s.splitlines():
            if '"type":"DOCHEAD"' in line:
                active = uid in line
            if active and '"type":"PAD"' in line:
                h,b = line.split('||')
                obj = json.loads(b.rstrip('|'))
                extra.extend(change(ref,obj))
                line = h+'||'+dump(obj)+'|'
            out.append(line)
        if extra:
            start = next(i for i,l in enumerate(out) if uid in l and '"type":"DOCHEAD"' in l)
            end = next(i for i in range(start+1,len(out)) if '"type":"DOCHEAD"' in out[i])
            ticket = max(json.loads(l.split('||')[0])['ticket'] for l in out[start:end] if l)
            for i,(layer,path) in enumerate(extra,1):
                head = dict(type='FILL', ticket=ticket+i,id='g2fill'+str(i))
                body = dict(groupId=0,netName='',layerId=layer,width=0.01,fillStyle='SOLID',
                            path=[path],locked=False,zIndex=ticket+i,isBridgingCopper=False,networkList=[],refs=[])
                out.insert(end+i-1,dump(head)+'||'+dump(body)+'|')
        s = '\n'.join(out)+'\n'
        print(ref,uid,len(extra))
    file.write_text(s,'utf8',newline='\n')
assert seen==set(names)
