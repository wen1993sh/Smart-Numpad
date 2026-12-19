from pathlib import Path
import hashlib,json,csv,itertools
root=Path(__file__).resolve().parent
r=root.parent/'G2-R3'
p=r/'Numpad-V1.enet'
assert hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name in (r/'SHA256.txt').read_text()
parts={c['props']['Designator']:c['pinInfoMap'] for c in json.loads(p.read_text('utf-8-sig'))['components'].values()}
def nets(k,*pins):
    return [parts[k][str(i)]['net'] for i in pins]
assert nets('J2',1,2,3,4)==['BAT','TS','GND','PACK_ID']
assert nets('U2',1,2,3,10,11)==['TS','BAT','BAT','SYS','SYS']
assert nets('R64',1,2)==['SYS','PACK_ID']
assert nets('Q8',1,2,3)==['PACK_ID','GND','UV_IN']
assert nets('U6',1,3,4,6)==['BAT_OK','UV_IN','UV_REF','SYS']
assert nets('R51',1,2)==['BAT','UV_IN']
ts=sorted((k,i) for k,v in parts.items() for i,a in v.items() if a['net']=='TS')
print('R3 TS:',ts)
print('R3 PACK_ID and BAT_OK nets verified. Hypothetical contact only, no circuit simulation.')
with (root/'states.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['插头就位','独立触点闭合','电池电压许可假设','PACK_ID','理想门控许可','观察'])
    for plug,closed,above in itertools.product((0,1),repeat=3):
        grant=bool(closed and above)
        status='一致' if plug==closed else ('误许可风险' if closed else '拒绝启动')
        out.writerow([plug,closed,above,int(not closed),int(grant),status])
print('NTC 10k +/-1%% and bias 72..78uA when valid input: %.4f..%.4f V'%(9900*72e-6,10100*78e-6))
print('Extra current through R64 if tied to TS at 0.75 V, SYS 4.5V: %.1f uA'%((4.5-.75)/100000*1e6))
print('At 75uA, 10k, SYS 4.5V and extra 100k pullup: %.4f V'%((75e-6+4.5/100000)/(1/10000+1/100000)))
