"""Pre-design only: R4 net audit and hypothetical CE window. No EDA writes."""
from pathlib import Path
from itertools import product
import csv, json, sys
root=Path(__file__).resolve().parent
m=json.loads((root.parent/'G2-R4/Numpad-V1.enet').read_text('utf-8-sig'))
pins={c['props']['Designator']:c['pinInfoMap'] for c in m['components'].values()}
def nets(k,nums):
    return [pins[k][str(n)]['net'] for n in nums]
assert nets('U2',[1,4,5,6])==['TS','GND','BQ_EN','BQ_EN']
assert nets('J2',[1,2,3,4])==['BAT','TS','GND','PACK_ID']
assert nets('R64',[1,2])==['SYS','PACK_ID']
assert nets('Q8',[1,2,3])==['PACK_ID','GND','UV_IN']
assert {(k,i) for k,p in pins.items() for i,v in p.items() if v['net']=='TS'}=={('J2','2'),('U2','1')}
def span(v,e):return (v*(1-e),v*(1+e))
def trial(r):
    # kOhm, uA, mV. Positive input current flows into comparator.
    for top,mid,bot,bias,ia,ib,ntc in product(span(22,.01),span(68,.01),span(56,.01),
            [72,78],[-.025,.025],[-.015,.015],span(r,.05)):
        # TS -> top -> INA+ -> mid -> INB- -> bot -> ground
        i=(bias*ntc+ia*(mid+bot)+ib*bot)/(ntc+top+mid+bot)
        vb=(i-ia-ib)*bot
        va=vb+(i-ia)*mid
        ts=va+i*top
        yield ts,va,vb
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['case','kOhm','TS_min_mV','TS_max_mV','A_min_mV','A_max_mV','B_min_mV','B_max_mV','decision'])
for label,r in [('short',0),('5C',22.05),('10C',17.96),('20C',12.09),('25C',10),
                ('40C',5.827),('45C',4.911)]:
    t,a,b=zip(*trial(r))
    if max(a)<387 or min(b)>404:state='stop'
    elif min(a)>404 and max(b)<387:state='allow'
    else:state='indeterminate'
    if label in ('short','5C','10C','45C'):assert state=='stop'
    if label in ('20C','25C'):assert state=='allow'
    out.writerow([label,r]+[round(f(col),2) for col in (t,a,b) for f in (min,max)]+[state])
