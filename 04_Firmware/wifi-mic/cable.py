import ctypes as c
import time
from collections import deque

u, w, p = c.c_uint32, c.c_uint16, c.c_void_p
class Caps(c.Structure):
    _fields_=[("mid",w),("pid",w),("version",u),("name",c.c_wchar*32),("formats",u),("channels",w),("reserved",w),("support",u)]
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
        win.waveOutGetErrorTextW(code,msg,256)
        raise RuntimeError(code,msg.value)

class Cable:
    """Queue 20 ms mono buffers on VB-CABLE only. Keep headers alive until done."""
    def __init__(self):
        devices=[]
        for i in range(win.waveOutGetNumDevs()):
            caps=Caps()
            check(win.waveOutGetDevCapsW(i,ref(caps),c.sizeof(caps)))
            if caps.name.casefold().startswith('cable input (vb-audio'):
                devices.append((i,caps.name))
        if len(devices)!=1:
            raise RuntimeError('Expected one VB-CABLE playback endpoint: '+str(devices))
        idx,name=devices[0]
        fmt=Format(1,1,16000,32000,2,16,0)
        self.handle=p()
        self.pending=deque()
        check(win.waveOutOpen(ref(self.handle),idx,ref(fmt),0,0,0))
        print('Output:',name,flush=True)

    def depth(self):
        while self.pending and self.pending[0][0].flags & 1:
            h,buf=self.pending.popleft()
            check(win.waveOutUnprepareHeader(self.handle,ref(h),c.sizeof(h)))
        return len(self.pending)

    def put(self,data):
        buf=c.create_string_buffer(data)
        h=Header(c.addressof(buf),len(data))
        check(win.waveOutPrepareHeader(self.handle,ref(h),c.sizeof(h)))
        self.pending.append((h,buf))
        check(win.waveOutWrite(self.handle,ref(h),c.sizeof(h)))

    def close(self):
        win.waveOutReset(self.handle)
        self.depth()
        check(win.waveOutClose(self.handle))
