"""Record only a uniquely named Numpad input via Windows WinMM."""
import ctypes as c
import sys, wave, time, array, statistics
from pathlib import Path

u, w, p = c.c_uint32, c.c_uint16, c.c_void_p
class Caps(c.Structure):
    _fields_=[("mid",w),("pid",w),("version",u),("name",c.c_wchar*32),("formats",u),("channels",w),("reserved",w)]
class Format(c.Structure):
    _pack_=1
    _fields_=[("tag",w),("channels",w),("rate",u),("bps",u),("align",w),("bits",w),("extra",w)]
class Header(c.Structure):
    _fields_=[("data",p),("size",u),("used",u),("user",p),("flags",u),("loops",u),("next",p),("reserved",p)]

win=c.windll.winmm
ref=c.byref
def check(code):
    if code:
        msg=c.create_unicode_buffer(256)
        win.waveInGetErrorTextW(code,msg,256)
        raise RuntimeError(code,msg.value)

inputs=[]
for i in range(win.waveInGetNumDevs()):
    cap=Caps()
    check(win.waveInGetDevCapsW(i,ref(cap),c.sizeof(cap)))
    if '(usb uac)' in cap.name.lower() or 'numpad usb mic' in cap.name.lower():
        inputs.append((i,cap.name))
if len(inputs)!=1:
    raise RuntimeError(inputs)
device,name=inputs[0]
fmt=Format(1,1,48000,96000,2,16,0)
handle=p()
check(win.waveInOpen(ref(handle),device,ref(fmt),0,0,1))
print(name,'48 kHz mono PCM16 supported',flush=True)
if sys.argv[1:]!=['--record']:
    sys.exit()
buf=c.create_string_buffer(960000)
hdr=Header(c.addressof(buf),len(buf))
check(win.waveInOpen(ref(handle),device,ref(fmt),0,0,0))
try:
    check(win.waveInPrepareHeader(handle,ref(hdr),c.sizeof(hdr)))
    try:
        check(win.waveInAddBuffer(handle,ref(hdr),c.sizeof(hdr)))
        check(win.waveInStart(handle))
        start=time.monotonic()
        while not hdr.flags&1 and time.monotonic()-start<13:
            time.sleep(.02)
        print('elapsed',time.monotonic()-start)
    finally:
        win.waveInReset(handle)
        win.waveInUnprepareHeader(handle,ref(hdr),c.sizeof(hdr))
finally:
    win.waveInClose(handle)
if hdr.used!=len(buf):
    raise RuntimeError(hdr.used)
path=Path(time.strftime('mic-usb-%Y%m%d-%H%M%S.wav'))
with path.open('xb') as stream, wave.open(stream,'wb') as wav:
    wav.setparams((1,2,48000,0,'NONE',''))
    wav.writeframes(buf.raw)
a=array.array('h',buf.raw)
print(path,'peak',max(map(abs,a)),'clipped',sum(x in (-32768,32767) for x in a))
print('RMS', [round(statistics.pstdev(a[i:i+48000])) for i in range(0,len(a),48000)])
