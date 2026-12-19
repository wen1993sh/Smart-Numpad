from pathlib import Path
import csv, hashlib, math
root=Path(__file__).resolve().parent
r3=root.parent/'G2-R3'
p=r3/'Pads.csv'
assert hashlib.sha256(p.read_bytes()).hexdigest()+'  Pads.csv' in (r3/'SHA256.txt').read_text()
with p.open(encoding='utf-8-sig') as f:
    pins=[r for r in csv.reader(f) if r[0]=='C370970' and r[2] in ('6','7')]
assert len(pins)==2 and all(r[1]=='ENC1' and r[7:10]==['90','OVAL','SLOT'] for r in pins)
assert pins[0][4:]==pins[1][4:]
pitch=abs(float(pins[0][3])-float(pins[1][3]))
length,width=map(float,pins[0][10:12])
# Photos show an outward bend. Neither sheet thickness nor root pitch is known.
along,span=2.3,13.0
print(f'R3 slot pitch={pitch:.3f}, nominal outer={pitch+width:.3f}, measured outside={span:.1f} mm')
print('Conditional symmetric movement per side, not a measured spring travel or pitch.')
ref_outer=12.5
print(f'ALPS rectangular nominal, required movement={(span-ref_outer)/2:.4f} mm')
for shrink in (0,.08):
    W,L=width-shrink,length-shrink
    dy=max(0,(along-L+W)/2)
    reach=math.sqrt((W/2)**2-dy**2)
    envelope=pitch+2*reach
    print(f'W={W:.2f} L={L:.2f} straight edge movement={(span-pitch-W)/2:.4f}, '
          f'full 2.3 mm edge movement={(span-envelope)/2:.4f}, '
          f'extra vs nominal rectangle={(ref_outer-envelope)/2:.4f}, '
          f'outer span limit at full edge={envelope:.4f} mm')
