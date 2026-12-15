import wave, array, math, sys, statistics
from pathlib import Path

path = Path(sys.argv[1])
with wave.open(str(path)) as w:
    rate = w.getframerate()
    assert rate in (16000,48000) and (w.getnchannels(),w.getsampwidth()) == (1,2)
    data = array.array('h',w.readframes(w.getnframes()))
# Second-order Butterworth high-pass filter at 80 Hz.
k = math.tan(math.pi * 80 / rate)
norm = 1 / (1+math.sqrt(2)*k+k*k)
a1 = 2*(k*k-1)*norm
a2 = (1-math.sqrt(2)*k+k*k)*norm
x1=x2=data[0]
y1=y2=0
out=[]
for x in data:
    y=norm*(x-2*x1+x2)-a1*y1-a2*y2
    x2,x1=x1,x
    y2,y1=y1,y
    out.append(y)
gain=min(16,29000/max(1,max(map(abs,out))))
print('gain',gain,'filtered RMS', [round(statistics.pstdev(out[i:i+rate])) for i in range(0,len(out),rate)])
with wave.open(str(path.with_name(path.stem+'-voice.wav')),'wb') as w:
    w.setparams((1,2,rate,0,'NONE',''))
    w.writeframes(array.array('h',(round(x*gain) for x in out)).tobytes())
