"""SW5 steady copper sheet estimate relative to L2.2, not ambient.
Run with Python, numpy and shapely 2 against the R2 board.
"""
from check import ps, tr, LineString
from shapely import union_all, contains_xy
import numpy as np
from math import hypot,sqrt

def copper(lines):
    pads=[ps[key][2] for key in ('U4.5','L2.2')]
    return union_all(pads+[LineString([a[3:5],a[5:]]).buffer(a[2]/2,32) for a in lines])

def solve(sheet,step):
    # Insulated perimeter. Cell centers, four neighbors, unit sheet conductance.
    x,y=np.meshgrid(np.arange(68.3+step/2,70.4,step),np.arange(9.7+step/2,16.75,step))
    mask=contains_xy(sheet,x,y)
    hot=mask & (abs(x-68.58)<.06) & (abs(y-16)<.09)
    cold=mask & (abs(x-69.19)<.14) & (abs(y-11.5)<.14)
    assert hot.any() and cold.any()
    free=mask & ~(hot|cold)
    ids=np.full(mask.shape,-1,dtype=int)
    ids[free]=np.arange(free.sum())
    ids[hot]=free.sum()
    ids[cold]=free.sum()+1
    adj=np.stack([np.roll(ids,d,axis)[free] for axis in (0,1) for d in (-1,1)])
    deg=(adj>=0).sum(axis=0)
    source=(adj==free.sum()).sum(axis=0)
    def mv(u):
        v=np.append(u,[0.,0.])
        return deg*u-v[adj[0]]-v[adj[1]]-v[adj[2]]-v[adj[3]]
    # Dirichlet contacts at 1 V and 0 V. Conjugate gradient solve.
    u=np.zeros(free.sum())
    r=source.astype(float)
    p=r.copy()
    rr=np.sum(r*r)
    for it in range(5000):
        z=mv(p)
        alpha=rr/np.sum(p*z)
        u+=alpha*p
        r-=alpha*z
        new=np.sum(r*r)
        if new<1e-18:break
        p=r+(new/rr)*p
        rr=new
    assert new<1e-18
    cur=np.sum(source*(1-u))
    assert abs(cur-np.sum((adj==free.sum()+1).sum(axis=0)*u))<1e-6
    return 1/cur

def report(sheet,step):
    sq=solve(sheet,step)
    print('step mm / sheet squares',step,round(sq,5))
    current=hypot(5*.8505/(3*.85),1.2/sqrt(12))
    for um,rho,k in [(35,1.75e-8,380),(30,2.2e-8,350)]:
        resistance=sq*rho/(um*1e-6)
        # The insulated sheet with only L2.2 at fixed T has an exact
        # temperature field (Vin*V - V**2/2)/(k*rho) for uniform k,rho.
        # Contact-to-contact thermal resistance for extra heat from U4.
        theta=sq/(k*um*1e-6)
        dt=.5*current**2*resistance*theta
        print(um,'um / mOhm / K per W / dT at RMS / dT at 2.70 A DC / mW budget at +10 K',
              *[round(a,4) for a in (resistance*1000,theta,dt,dt*(2.7/current)**2,(10-dt)*1000/theta)])
if __name__=='__main__':
    lines=[a for a in tr if a[0]=='SW5']
    assert all(a[1]==2 for a in lines)
    area=copper(lines)
    print('SW5 area incl. pads mm2',round(area.area,4))
    for step in (.025,.02,.0125):report(area,step)
