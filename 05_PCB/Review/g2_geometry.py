"""Read embedded V1.8 footprints only. Preserve native path and angle fields (mil, degrees)."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
source = root / 'inputs/2026-12-18/V1.8'
def read(name):
    return list(csv.reader((source / name).read_text('utf-8-sig').splitlines()))[1:]

nets = {(row[0], row[1]): row[-1] for row in read('Pins.csv')}
for i in range(1, 20):
    assert [nets[f'LED{i:02}', p] for p in '1234'] == [
        'GND', f'PIX{i:02}', '5V_LED', f'PIX{i+1:02}' if i < 19 else '']
names = 'U2 U3 U4 U6 U7 J1 MIC1 ENC1 K01 LED01'.split()
refs = {row[7]: row[0] for row in read('BOM.csv') if row[0] in names}
assert sorted(refs.values()) == sorted(names)
data = {name: [] for name in names}
for file in sorted((source / 'Numpad-V1').rglob('*.esch2')):
    ref = None
    for line in file.read_text('utf8').splitlines():
        if '||' not in line:
            continue
        head, body = line.split('||', 1)
        kind = json.loads(head)['type']
        if kind == 'DOCHEAD':
            ref = refs.get(json.loads(body.rstrip('|'))['uuid'])
        elif ref and kind in ('PAD', 'FILL'):
            obj = json.loads(body.rstrip('|'))
            if kind == 'FILL' and obj['layerId'] not in (7, 12):
                continue
            keys = ('layerId num centerX centerY padAngle relativeAngle hole plated defaultPad '
                    'topSolderExpansion topPasteExpansion path width').split()
            data[ref].append([kind, {k: obj[k] for k in keys if k in obj}])

with (root / 'G2-Geometry.csv').open('w', encoding='utf-8-sig', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['Ref','Type','Layer','Pad','Net','Fields_mil_deg'])
    for ref, items in data.items():
        assert any(t == 'PAD' for t, _ in items), ref
        for kind, obj in items:
            pad = obj.get('num', '')
            out.writerow([ref, kind, obj['layerId'], pad, nets.get((ref, pad), ''),
                          json.dumps(obj, separators=(',', ':'))])
        print(ref, len(items))
