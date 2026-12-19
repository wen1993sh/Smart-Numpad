"""Hypotheses for the factory 2-pin pack only. Same R3 stress inputs."""
from itertools import product
from pathlib import Path
import csv,sys
ref=Path(__file__).resolve().parent.parent/'G2-R3/Corners.csv'
def tol(k):
    return (k*.99,k*1.01)
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['R51_k','R52_k','R53_k','edge','min_V','max_V'])
for ra,rb,rf in [(180,100,2200),(196,100,3900)]:
    for edge,vo in [('rise',(0,.2)),('fall',(2.8,4.5))]:
        values=[v*(1+a/b+a/f)-o*a/f for a,b,f,v,o in
                product(tol(ra),tol(rb),tol(rf),(1.206,1.277),vo)]
        bounds=[round(fn(values),6) for fn in (min,max)]
        if ra==180:
            with ref.open(encoding='utf-8-sig') as h:
                base=next(row for row in csv.reader(h) if row[0]=='BAT_OK '+edge)
            assert bounds==list(map(float,base[1:3]))
        out.writerow([ra,rb,rf,edge,*bounds])
