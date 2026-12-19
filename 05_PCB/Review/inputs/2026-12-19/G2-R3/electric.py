"""R3 contract screens. Assertions also guard against rerunning on changed circuits."""
from pathlib import Path
import json, csv, itertools, math
root=Path(__file__).resolve().parent
with (root/'BOM.csv').open(encoding='utf-8-sig') as f:
    bom={r['位号']:r for r in csv.DictReader(f)}
components=json.loads((root/'Numpad-V1.enet').read_text('utf-8-sig'))['components']
nets={c['props']['Designator']:{n:x['net'] for n,x in c['pinInfoMap'].items()} for c in components.values()}
def check(k,*expected):
    assert [nets[k][str(i+1)] for i in range(len(expected))]==list(expected),k
def ohm(k):
    mpn=bom[k]['候选订货号']
    assert mpn.startswith('0603WAF') and mpn.endswith('T5E')
    code=mpn[7:-3]
    return int(code[:-1])*10**int(code[-1])
def limit(k):return ohm(k)*.99,ohm(k)*1.01
for k,g,d in [('Q1','VBUS','VBUS_DET'),('Q3','3V3','ADC_GATE'),('Q4','OE_DELAY','LED_OEN'),
              ('Q7','OFF_REQ','BAT_SENSE'),('Q8','PACK_ID','UV_IN'),('Q9','USB_ALIVE','BQ_EN')]:
    check(k,g,'GND',d)
    assert bom[k]['商城参考编号']==('C20917' if k=='Q9' else 'C727149')
check('Q2','ADC_GATE','BAT','ADC_SRC')
check('J2','BAT','TS','GND','PACK_ID')
check('U2','TS','BAT','BAT','GND','BQ_EN','BQ_EN','','GND','','SYS','SYS','ILIM','VBUS','','','ISET','GND')
check('U6','BAT_OK','GND','UV_IN','UV_REF','UV_REF','SYS')
check('U7','GND','CHG_EN2','3V3','GND','USB_ALIVE','T_CAP','T_RC','3V3')
check('SWP','OFF_REQ','BAT_OK','EN_3V3','','RGB_EN','EN_LED','','')
for k,a,b in [('R66','3V3','BQ_EN'),('R65','3V3','T_RC'),('C55','T_CAP','T_RC'),
              ('R51','BAT','UV_IN'),('R52','UV_IN','GND'),('R53','BAT_OK','UV_IN'),
              ('R54','BAT','ADC_GATE'),('R58','5V_LED','LED_OEN'),('R3','3V3','VBUS_DET'),
              ('R64','SYS','PACK_ID'),('R69','USB_ALIVE','GND'),('R1','3V3','EN'),('C3','EN','GND')]:
    check(k,a,b)
assert bom['C55']['规格或键名']=='100nF' and bom['C3']['规格或键名']=='1uF'
data=[['case','min','max','unit','scope']]
def add(key,x,y,unit,scope):
    if key in ('EN tau nominal','OFF residual model'): x=y  # single scenario
    data.append([key,round(x,6),round(y,6),unit,scope])
lo,hi=3.2245,3.458
bat,sys,led=4.23,4.5,5.1654
a,b=limit('R66')
add('BQ_EN high budget at 1.4V',(lo-1.4)/b*1e6-20,(hi-1.4)/a*1e6-20,'uA','two 10uA inputs; available for Q9 and board')
add('BQ_EN low required at 0.4V',(lo-.4)/b*1e6,(hi-.4)/a*1e6+2,'uA','2uA allowance based on 0V input test, not specified at 0.4V')
add('U7 static Q high screen',lo-.1,hi,'V','100uA load condition; excludes Q9 gate transient')
add('R69 high load',0,hi/limit('R69')[0]*1e6,'uA','excluding leakage')
for k,r,v in [('Q1','R3',hi),('Q3','R54',bat),('Q4','R58',led)]:
    add(k+' pull-up at 0.4V',0,(v-.4)/limit(r)[0]*1e6,'uA','resistor only; 0.4V is a screening point')
add('Q7 clamp',0,bat/limit('R55')[0]*1e6,'uA','upper bound; excludes stored charge')
add('Q8 clamp',0,(bat/limit('R51')[0]+sys/limit('R53')[0])*1e6,'uA','upper bound; excludes stored charge')
add('Q2 abs VGS at BAT 3.0V',3-.4,3,'V','conditional Q3 achieves 0.4V')
add('Q2 gate drift per 1uA',limit('R54')[0]*1e-6,limit('R54')[1]*1e-6,'V','Q3 off')
add('ADC node floating clamp per 1uA',limit('R56')[0]*1e-6,limit('R56')[1]*1e-6,'V','Q2 leakage via R56, Q7 off, no MCU current')
for key,output in [('rise',(0,.2)),('fall',(2.8,4.5))]:
    vv=[th*(1+ra/rb+ra/rf)-vo*ra/rf for ra,rb,rf,th,vo in itertools.product(
        limit('R51'),limit('R52'),limit('R53'),(1.223-.009-.008,1.260+.009+.008),output)]
    add('BAT_OK '+key,min(vv),max(vv),'V','stress envelope only; see report')
add('Q8 leakage shift per 1uA',limit('R51')[0]*1e-6,limit('R51')[1]*1e-6,'V','at BAT threshold')
a,b=limit('R65')
add('K times effective C for 3-7ms',.003/a*1e9,.007/b*1e9,'nF','sufficient for all R65 +/-1%')
add('U7 width K=0.98',a*.98*90e-6,b*.98*110e-6,'ms','C55 initial +/-10%, K typical scenario')
add('U7 width sensitivity',a*.93*90e-6*.85*.8,b*1.05*110e-6*1.15,'ms','assumed K and capacitance changes, not limits')
add('EN tau nominal',0,ohm('R1')*.001,'ms','R1 C3 step; not reset guarantee')
add('OFF residual model',0,(142500+ohm('R66'))*66e-6*math.log(3.3*142500/(142500+ohm('R66'))/.4),'s','C34-36 only and typical BQ pull-downs, Q9 off, no other loads')
a,b=limit('RSET')
add('ICHG program',797/b*1000,975/a*1000,'mA','not USB100 delivered current')
add('IPRE program',70/b*1000,106/a*1000,'mA','not USB100 delivered current')
add('ITERM USB100',.027*797/b*1000,.04*975/a*1000,'mA','ITERM open, DPPM and thermal loops inactive')
add('TS hot trip',.270/78e-6/1000,.330/72e-6/1000,'kohm','falling TS')
add('TS cold trip',2/78e-6/1000,2.2/72e-6/1000,'kohm','rising TS')
add('USB100 plus R4 at 5V',90+5000/limit('R4')[1],100+5000/limit('R4')[0],'mA','excluding all other VBUS branches')
# AOS AO3400A, supplier PO-00001 N footprint. These are design screens.
assert bom['Q9']['候选订货号']=='AO3400A'
required=next(v[2] for v in data if v[0].startswith('BQ_EN low'))
budget=next(v[1] for v in data if v[0].startswith('BQ_EN high'))
add('Q9 low estimate',0,required*.048,'uV','25C 2.5V Rds rating; not a full-temperature VOL specification')
add('Q9 leakage headroom',budget-5,budget-1,'uA','using 30V IDSS 55C and 25C at zero gate bias')
tau=ohm('R69')*630e-6
add('Q9 high-Z gate tau',tau,tau,'us','630pF typical; ignores U7 active output and nonlinear capacitance')
with (root/'Corners.csv').open('w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows(data)
print('Circuit guards OK',len(data)-1,'screens')
