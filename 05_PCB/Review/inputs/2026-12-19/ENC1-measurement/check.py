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
tab,along,span=0.9,2.3,13.0  # one user's sample, assumed rectangular cross section
print(f'pitch {pitch:.3f}, outer {pitch+width:.3f}, inferred tab pitch {span-tab:.3f} mm')
for shrink in (0,.08):
    W,L=width-shrink,length-shrink
    dy=max(0,(along-L+W)/2)
    reach=math.sqrt((W/2)**2-dy**2)
    print(f'W={W:.2f} L={L:.2f} straight edge clearance/side={(pitch+W-span)/2:.4f}, '
          f'corner lateral clearance/side={reach-(span-pitch)/2:.4f}, '
          f'max outer span={pitch+2*reach:.4f}, centered tab radial clearance={W/2-math.hypot(tab/2,dy):.4f} mm')
