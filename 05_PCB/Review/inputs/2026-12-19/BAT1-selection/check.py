from pathlib import Path
import csv, hashlib, json
root=Path(__file__).resolve().parent
r=root.parent/'G2-R3'
pcb=root.parents[3]
def rows(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
for name in ('BOM.csv','Corners.csv','Numpad-V1.enet'):
    assert hashlib.sha256((r/name).read_bytes()).hexdigest()+'  '+name in (r/'SHA256.txt').read_text()
bom={x[0]:x for x in rows(r/'BOM.csv')}
assert bom['U2'][3]=='BQ24074RGTR' and bom['RSET'][2]=='3.01k'
parts={c['props']['Designator']:c['pinInfoMap'] for c in json.loads((r/'Numpad-V1.enet').read_text('utf-8-sig'))['components'].values()}
def nets(k,*pins):
    return [parts[k][str(i)]['net'] for i in pins]
assert nets('J2',1,2,3,4)==['BAT','TS','GND','PACK_ID']
assert nets('U2',1,5,6,14,15,16)==['TS','BQ_EN','BQ_EN','','','ISET']
assert nets('Q8',1,2,3)==['PACK_ID','GND','UV_IN']
assert nets('R64',1,2)==['SYS','PACK_ID']
power={v[0]:float(v[3]) for v in rows(pcb/'Power-V1.csv')}
cases={x[0]:(float(x[1]),float(x[2])) for x in rows(r/'Corners.csv')}
low,high=cases['ICHG program']
print('R3 charger, ISET, TMR, ITERM and J2 verified. 3V SYS model (mA):',power)
print('Fast phase equivalent mAh (4h x low, 5h x nominal, 6h x high):',round(4*low),5*296,round(6*high))
print('Max path resistance at 3.70V, BAT_OK falling stress high and 3A (mOhm):',round((3.7-cases['BAT_OK fall'][1])/3*1000,2))
with (root/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['型号','mAh','厚或直径mm','宽mm','长mm','平面余宽mm','平面余长mm','20mm外厚减电芯mm','电流依据','目录折算A','按100mA补等量小时','按70mA补等量小时','按最低编程电流等效小时','目录电流减SYS脉冲A_仅筛查'])
    for name,cap,h,w,l,basis,amp in [
      ('CU-J450-V3',1500,7.5,35,68,'最大值，三针，超宽',3.0),
      ('CU-J890R-V1',2600,20,20,68,'整包限流，三针，超高',3.0),
      ('LPHD6125048',700,6.1,25,48,'电芯5C',.7*5),
      ('LPHDA620072',1800,10.6,20,72,'电芯5C',1.8*5),
      ('LP14430A',650,14.1,14.1,43,'产品页最大值，连续待核',3.0),
      ('LP102580',2500,10,25,82,'标准版连续1C',2.5)]:
        out.writerow([name,cap,h,w,l,round(29-w,2),96-l,round(20-h,2),basis,amp,cap/100,round(cap/70,2),round(cap/low,2),round(amp-power['pulse_only']/1000,3)])
print('6 screened; no approved SKU. No pack, charge time or protection guarantee.')
