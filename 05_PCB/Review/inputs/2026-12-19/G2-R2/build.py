"""Build R2 from frozen R1. The output directory must not exist."""
from pathlib import Path
import csv, hashlib, json, shutil, sys

base = Path(__file__).resolve().parents[2] / '2026-12-18'
dest = Path(sys.argv[1])
names = {'J2':'S4B_XH_A_1_D100_G2R2','ESD2':'TPD1E10B06_DPY0002A_G2R2'}
with (base/'G2-R1.1/BOM.csv').open(encoding='utf-8-sig') as stream:
    parts = {r['位号']:r for r in csv.DictReader(stream)}
shutil.copytree(base/'G2-R1/Numpad-V1',dest)
for ref,name in names.items():
    u = parts[ref]['封装UUID']
    uid = hashlib.sha256(('SmartNumpad/'+name).encode()).hexdigest()[:16]
    f, = [p for p in dest.rglob('*.esch2') if u in p.read_text('utf8')]
    text = f.read_text('utf8').replace(parts[ref]['库封装名称'],name)
    text = text.replace(u,uid).replace(uid+'|',u+'|')
    assert text.count(uid)==(3 if ref=='J2' else 7)
    lines = text.splitlines()
    changed = []
    for i,line in enumerate(lines):
        if '"type":"DOCHEAD"' in line:
            active = uid in line
        if active and '"type":"PAD"' in line:
            head,body = line.split('||')
            p = json.loads(body.rstrip('|'))
            changed.append(p['num'])
            if ref=='J2':
                assert p['plated'] and p['hole']['holeType']=='ROUND'
                p['hole'].update(width=39.37008,height=39.37008)
            else:
                assert p['padAngle']==0
                p.update(centerX=round((-.35 if p['num']=='1' else .35)/.0254,5),
                         centerY=0,padOffsetX=0,padOffsetY=0)
                p['defaultPad'].update(width=round(.30/.0254,5),height=round(.50/.0254,5))
            lines[i]=head+'||'+json.dumps(p,ensure_ascii=False,separators=(',',':'))+'|'
    assert sorted(changed)==list('1234' if ref=='J2' else '12')
    f.write_text('\n'.join(lines)+('\n' if text.endswith('\n') else ''),encoding='utf8',newline='\n')
    print(ref,uid,changed)
