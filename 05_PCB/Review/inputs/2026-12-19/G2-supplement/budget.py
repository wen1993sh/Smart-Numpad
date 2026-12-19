"""Read the frozen power budget. No EDA or firmware writes."""
from pathlib import Path
import csv, sys, runpy
from math import floor
here = Path(__file__).resolve().parent
pcb = here.parents[3]
b = runpy.run_path(str(pcb/'power_budget.py'))
b['check']()
n, idle, ch, eta, logic = [b[k] for k in ('N','IDLE_MA','CHANNEL_MA','ETA','LOGIC_MA')]
assert n == 19 and ch == 14.5
with (pcb/'Power-V1.csv').open(encoding='utf-8-sig') as f:
    reference = {row[0]:float(row[2]) for row in list(csv.reader(f))[1:]}
def watts(led):
    return (3.3*logic+5*led)/eta/1000
base = idle*n+5
limit = floor(.05*n*3*255)
assert limit == 726
out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['screen','5V_LED_mA','SYS_W','SYS_3V_mA','SYS_3V3_mA','headroom_3V_vs_1200mA'])
for mode,channels in [('rail_off',None),('black',0),('white_10',.1*3*n),
                      ('white_20',.2*3*n),('white_70',.7*3*n),('avg_code_726',limit/255),('white_12_of_255',n*3*12/255),
                      ('peak_6_channels',6),('pulse_only',3*n)]:
    led = 0 if channels is None else base+ch*channels
    w = watts(led)
    if mode in reference:
        assert round(w,3)==reference[mode]
    if mode=='peak_6_channels':
        assert w/3 < 1.08 < watts(led+ch)/3
    out.writerow([mode]+[round(v,4) for v in (led,w,1000*w/3,1000*w/3.3,1200-1000*w/3)])
