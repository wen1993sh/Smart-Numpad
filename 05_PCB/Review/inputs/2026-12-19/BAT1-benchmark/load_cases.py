"""Screening only. Inputs are hypotheses, not average current measurements."""
from pathlib import Path
import runpy
b = runpy.run_path(str(Path(__file__).resolve().parents[4]/'power_budget.py'))
b['check']()
n, idle, ch, efficiency = (b[k] for k in ('N','IDLE_MA','CHANNEL_MA','ETA'))
assert (n,idle,ch,efficiency)==(19,1,14.5,.85)
led = n*(idle+3*ch*12/255)+5
print('logic_3v3_mA,SYS_V,off_mA,white12_avg_mA')
for logic in [100,200,300,400,650]:
    for v in [3.0,3.7]:
        values=[(3.3*logic+5*i)/(efficiency*v) for i in (0,led)]
        print(f'{logic},{v},{values[0]:.1f},{values[1]:.1f}')
        if v==3 and logic==650:
            assert round(values[0])==841 and round(values[1])==964
# Hypothetical SYS-side continuous ceiling; no headroom, no transient or leakage allowance.
assert round((600*3*.85-5*led)/3.3)==368
assert round(600*3*.85/3.3)==464
