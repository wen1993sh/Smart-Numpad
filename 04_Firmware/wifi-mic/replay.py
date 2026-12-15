"""Run the live filter packet by packet against a saved board recording."""
import time, sys, wave
from pathlib import Path
from denoise import Denoiser, np

src=Path(sys.argv[1])
with wave.open(str(src)) as w:
    assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,16000)
    data=w.readframes(w.getnframes())
processor=Denoiser()
frames=[]
times=[]
for pos in range(0,len(data)+1280,640):
    start=time.perf_counter()
    frames.append(processor.process(data[pos:pos+640].ljust(640,b'\0')))
    times.append((time.perf_counter()-start)*1000)
out=b''.join(frames)[processor.delay*2:][:len(data)]
assert len(out)==len(data)
with wave.open(str(src.with_name(src.stem+'-live.wav')),'wb') as w:
    w.setparams((1,2,16000,0,'NONE',''))
    w.writeframes(out)
print('packet ms p50 p99 max',np.percentile(times,[50,99,100]))
for name in [src,src.with_name(src.stem.replace('-raw','-processed')+'.wav'),src.with_name(src.stem+'-clean.wav'),src.with_name(src.stem+'-live.wav')]:
    if not name.exists(): continue
    with wave.open(str(name)) as w:
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
    noise=x[8000:32000].std()
    mid=x[48000:192000].std()
    print(name.name,'quiet',round(noise),'middle',round(mid),'diff dB',round(20*np.log10(mid/noise),1),'peak',max(abs(x)))
