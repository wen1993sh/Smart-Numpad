"""Offline A/B preview for the 18-second power test. Requires quiet ends."""
import sys, wave
from pathlib import Path
import numpy as np
src=Path(sys.argv[1])
with wave.open(str(src)) as w:
    assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,16000,2)
    x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
n,hop=512,128
window=np.hanning(n)
padded=np.pad(x,(n,n))
blocks=np.lib.stride_tricks.sliding_window_view(padded,n)[::hop]
spec=np.fft.rfft(blocks*window)
freq=np.fft.rfftfreq(n,1/16000)
t=(np.arange(len(spec))*hop-n/2)/16000
quiet=((t>.4)&(t<2))|((t>len(x)/16000-2)&(t<len(x)/16000-.25))
power=abs(spec)**2
noise=np.maximum(1,power[quiet].mean(0))
def smooth(a,axis):
    return np.apply_along_axis(lambda v:np.convolve(v,[.1,.2,.4,.2,.1],'same'),axis,a)
ratio=smooth(smooth(power/noise,0),1)
gain=.10+.9*np.clip((ratio-1.3)/(ratio+1),0,1)
gain*=1/np.sqrt(1+(260/np.maximum(1,freq))**8)
gain*=1+1.1*np.clip((freq-400)/900,0,1)
y=np.zeros(len(padded))
for i,block in enumerate(np.fft.irfft(spec*gain)):
    y[i*hop:i*hop+n]+=block*window
y=y[n:n+len(x)]/1.5
y=29000*np.tanh(y*4300/max(1,np.percentile(abs(y),98))/29000)
with wave.open(str(src.with_name(src.stem+'-clean.wav')),'wb') as w:
    w.setparams((1,2,16000,0,'NONE',''))
    w.writeframes(np.rint(y).astype('<i2').tobytes())
print('samples',len(y),'peak',int(abs(y).max()),'quiet rms',round(y[8000:32000].std()),'middle rms',round(y[48000:192000].std()))
