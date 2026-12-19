from pathlib import Path
import shutil,sys
src=Path(__file__).resolve().parent.parent/'G2-R2/Numpad-V1'
dest=Path(sys.argv[1])
shutil.copytree(src,dest)
p=dest/'sch/Schematic1/07_Interlocks.esch2'
lines=p.read_bytes().decode().splitlines(True)
assert '52883d332e9b36c5' in lines[340] and 'a76c7ecd5b6112ff' in lines[442] and '"Q9"' in lines[449]
def change(line):
    return line.replace('52883d332e9b36c5','de37284044af0d23').replace('2N7002','AO3400A').replace('C727149','C20917').replace('TWGMC(迪嘉)','Alpha & Omega Semiconductor')
for i in range(442,466):
    if 'a76c7ecd5b6112ff' in lines[i]:
        lines[i]=change(lines[i])
assert 'Alpha & Omega' in lines[463]
lines[342:342]=[change(l) for l in lines[340:342]]
p.write_bytes(''.join(lines).encode())
