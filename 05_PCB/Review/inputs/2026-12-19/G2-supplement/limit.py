"""Review model only. One complete RGB frame in, no hardware writes."""
from itertools import product
from random import Random

def limit(frame, *, qualified=False, all_channel_peak=False):
    if len(frame)!=19 or any(len(p)!=3 or any(type(x)!=int or not 0<=x<=255 for x in p) for p in frame):
        raise ValueError('19 RGB pixels, unsigned bytes only')
    # A dim frame can still produce simultaneous full-current PWM pulses.
    # Do not silently drop colors to fit the six-channel diagnostic envelope.
    active=sum(v>0 for p in frame for v in p)
    if not qualified or active==0 or (active>6 and not all_channel_peak):
        return False, [(0,0,0)]*19
    # One global linear gain. 12/255 full white is below the 5% screen.
    result=[tuple(x*12//255 for x in p) for p in frame]
    return any(any(p) for p in result),result

if __name__=='__main__':
    r=Random(3)
    tests=0
    for n,level,ready,peak in product(range(58),(0,1,21,22,127,255),(False,True),(False,True)):
        raw=[level]*n+[0]*(57-n)
        frame=[raw[i:i+3] for i in range(0,57,3)]
        on,out=limit(frame,qualified=ready,all_channel_peak=peak)
        assert on==(ready and (peak or n<=6) and n>0 and level>=22)
        assert sum(map(sum,out))<=684
        if not peak: assert sum(v>0 for p in out for v in p)<=6
        tests+=1
    for _ in range(1000):
        frame=[[r.randrange(256) for _ in range(3)] for _ in range(19)]
        assert not limit(frame)[0]
        _,out=limit(frame,qualified=True,all_channel_peak=True)
        assert max(map(max,out))<=12 and sum(map(sum,out))<=684
        tests+=1
    print(tests,'frame cases passed; no physical load test')
