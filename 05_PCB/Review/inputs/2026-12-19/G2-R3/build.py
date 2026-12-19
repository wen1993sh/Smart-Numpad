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
import json
def bind(line):
    return line.replace('SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR','AO3400A_AOS_PO00001N_R3').replace('bdad16194d454cb292a50525f39c3ffd','6167ad40a03cfbaa').replace('6167ad40a03cfbaa|','bdad16194d454cb292a50525f39c3ffd|')
for i,line in enumerate(lines):
    if 'a76c7ecd5b6112ff' in line:lines[i]=bind(line)
fp=[bind(l) for l in lines[293:340]]
assert '6167ad40a03cfbaa' in fp[0]
for i,l in enumerate(fp):
    if '"type":"PAD"' not in l:continue
    h,v=l.split('||')
    x=json.loads(v.rstrip('|\r\n'))
    x.update(centerX=47.24409 if x['num']!='3' else -47.24409,centerY={'1':-37.40157,'2':37.40157,'3':0}[x['num']],padOffsetX=0,padOffsetY=0)
    x['defaultPad'].update(width=31.49606,height=31.49606)
    fp[i]=h+'||'+json.dumps(x,separators=(',',':'))+'|'+l[len(l.rstrip('\r\n')):]
lines[340:340]=fp
p.write_bytes(''.join(lines).encode())
