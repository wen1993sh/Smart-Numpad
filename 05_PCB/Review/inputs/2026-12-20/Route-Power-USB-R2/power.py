"""R2 局部铜线筛查。长度按底面中心线，支路、过孔、铜面与芯片另计。"""
from check import tr, math
i_sys=2.509
i_avg=5*.8505/(3*.85)
ripple=3*(1-3/5)/(1e-6*1e6)
i_rms=math.hypot(i_avg,ripple/math.sqrt(12))
i_pk=i_avg+ripple/2
print('U4 Iavg, dIpp, Irms, Ipk',*(round(x,4) for x in (i_avg,ripple,i_rms,i_pk)))
def rise(w,i):
    return (i/(.048*(w*.035/.0254**2)**.725))**(1/.44)
def route(net,i,points):
    length=squares=0
    for a,b in zip(points,points[1:]):
        w,=[round(t[2],4) for t in tr if t[:2]==[net,2] and
            min(math.dist(t[3:],a+b),math.dist(t[3:],b+a))<.0001]
        length+=math.dist(a,b)
        squares+=math.dist(a,b)/w
        print(net, 'L / w / uniform dT',round(math.dist(a,b),4),w,round(rise(w,i),2))
    eq=length/squares
    r=.0175/.035*squares
    print(net,'L, equivalent w, mOhm, mV, mW',*(round(x,4)for x in (length,eq,r,r*i,r*i*i)))
    if i==i_sys:assert eq>=1.2
    if net=='SW5':print('peak mV',round(r*i_pk,3))
route('SYS',i_sys,[(41.42,18),(40.61,18),(40.30,18),(40.30,19.45),(39.75,20),(39.75,21.52)])
route('BAT',i_sys,[(44.58,18),(45.39,18),(45.62,18),(45.62,18.26),(45.82,18.46),(46.32,18.96),(46.32,20.4)])
route('SYS',i_rms,[(65.4,14.7),(66.82,14.7),(66.82,11.5)])
route('SW5',i_rms,[(68.75,16),(69.14,16),(69.26,16),(69.39,16),(69.58,16),(69.75,15.83),(69.75,13.6),(69.19,13.04),(69.19,11.5)])
route('GND',i_rms*math.sqrt(.4),[(68.75,15.37),(68.75,15.17),(68.75,14.71),(68.48,14.44)])
