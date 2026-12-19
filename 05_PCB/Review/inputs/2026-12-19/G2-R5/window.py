"""R4 input assertions and independent CE window screen. No hardware access."""
from pathlib import Path
import json
from itertools import product

base = Path(__file__).resolve().parent
data = json.loads((base.parent/'G2-R4/Numpad-V1.enet').read_text('utf-8-sig'))
nets = {c['props']['Designator']: {p:v['net'] for p,v in c['pinInfoMap'].items()}
        for c in data['components'].values()}
assert len(nets) == 189
assert nets['J2'] == dict(zip('1234', ['BAT','TS','GND','PACK_ID']))
assert [nets['U2'][p] for p in '1456'] == ['TS','GND','BQ_EN','BQ_EN']
assert nets['Q8'] == dict(zip('123', ['PACK_ID','GND','UV_IN']))
assert nets['R64'] == {'1':'SYS','2':'PACK_ID'}

# kOhm. Two signed margins, both strictly positive to allow charge request.
parts={c['props']['Designator']:c['props']['Value'] for c in json.loads((base/'Numpad-V1.enet').read_text('utf-8-sig'))['components'].values()}
assert [parts['R'+str(i)] for i in range(70,74)]==['10k','200k','124k','187k']
rows = ['case,corners,allow,deny,min_hot_mV,min_cold_mV']
for case,r in [('short',0),(5,22.05),(10,17.96),(20,12.09),(25,10),(40,5.827),(45,4.911),('open',None)]:
    margins = []
    for a,b,c,d,e,f,g,h in product((-1,1),repeat=8):
        vt = 3.75 + .75*a
        top,mid,bot = 200*(1+.01*b),124*(1+.01*c),187*(1+.01*d)
        total = top + mid + bot
        ntc = (r or 0)*(1+.05*e)
        sense = vt if r is None else vt*ntc/(10*(1+.01*f)+ntc)
        margins.append((sense-vt*bot/total+.020*g, vt*(bot+mid)/total-sense+.020*h))
    passed = sum(min(m)>0 for m in margins)
    if case in ('short','open',5,10,45):
        assert passed == 0
    if case in (20,25):
        assert passed == len(margins)
    rows.append(f'{case},{len(margins)},{passed},{len(margins)-passed},'
                + ','.join(f'{min(col)*1000:.2f}' for col in zip(*margins)))
(base/'window.csv').write_bytes(('\n'.join(rows)+'\n').encode())
print('\n'.join(rows))
