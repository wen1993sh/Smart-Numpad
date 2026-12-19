"""Passive TS screen for Review-12. No hardware access. Python 3.10+."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
parts = json.loads((root.parent/'G2-R4/Numpad-V1.enet').read_text('utf-8-sig'))['components']
def nodes(net):
    return sorted(f"{c['props']['Designator']}.{pin}" for c in parts.values()
                  for pin, info in c['pinInfoMap'].items() if info['net']==net)

assert nodes('TS') == ['J2.2','U2.1']
assert nodes('PACK_ID') == ['J2.4','Q8.1','R64.2','TP18.1']
print('TS:', *nodes('TS'), 'PACK_ID:', *nodes('PACK_ID'))
# BQ24074 electrical characteristics, charging with valid VIN.
# mV / uA = kOhm. Test boundaries from within the allowed temperature band.
cold_min = 2200 / 72
hot_max = 270 / 78
print(f'Cold-stop R >= {cold_min:.4f} kOhm. Hot-stop R <= {hot_max:.4f} kOhm.')
# Semitec 103AT nominal values; no sensor or thermal error included.
for temp, r in [(5,22.05),(10,17.96),(45,4.911)]:
    low, high = r*72, r*78
    print(f'{temp} degC: {r} kOhm, {low:.3f}..{high:.3f} mV')
    assert 330 < low <= high < 2000
print('FAIL: nominal 103AT does not enforce 10..45 degC on R4.')
