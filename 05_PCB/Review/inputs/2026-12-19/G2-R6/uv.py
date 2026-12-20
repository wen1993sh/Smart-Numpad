from itertools import product
from math import log
for a,b,c in [(196,100,3900),(20,10,390)]:
 for edge,out in [('rise',(0,.2)),('fall',(2.8,4.5))]:
  vals=[];dyn=[]
  for x,y,z,v,o in product(*[(r*.99,r*1.01) for r in (a,b,c)],(1.206,1.277),out):
   t=v*(1+x/y+x/z)-o*x/z
   tau=1/(1/x+1/y+1/z)
   vals.append(t)
   for dv,leak in product((-.01,.01),(-1,1)):
    u=t+dv*(1+x/y+x/z)+leak*.001*x
    dyn.append((u,tau*1.2))
  lo=min(dyn)[0];hi=max(dyn)[0];tau=max(t for u,t in dyn)
  print(a,edge,'nom corners V',round(min(vals),4),round(max(vals),4),'stress V',round(lo,4),round(hi,4),'tau_max ms',round(tau,3))
  if edge=='fall':
   for final in (3.3,3.2,3.0):
    print('4.2 ->',final,'crossing ms',round(tau*log((4.2-final)/(lo-final)),3) if lo>final else 'not guaranteed')
