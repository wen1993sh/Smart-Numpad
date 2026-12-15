"""Explicit 18 s diagnostic only. Normal live mode never writes audio."""
import sys, time, wave, subprocess
from pathlib import Path
import live

if sys.argv[1:] != ['--record']:
    raise SystemExit('Use --record for an 18 second local recording')
stamp=time.strftime('%Y%m%d-%H%M%S')
raw_frames=[]
filtered=[]
class Tap(live.Voice):
    def process(self, packet):
        output=super().process(packet)
        raw_frames.append(packet)
        filtered.append(output)
        return output

live.Voice=Tap
sys.argv=[sys.argv[0],'--seconds','18','--classic']
def capture():
    time.sleep(1.6)
    subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('check_cable.py')),'--record'],check=True)

import threading
worker=threading.Thread(target=capture)
worker.start()
try:
    live.main()
finally:
    worker.join()
    for label,frames in [('raw',raw_frames),('processed',filtered)]:
        if frames:
            name=f'mic-test-{stamp}-{label}.wav'
            with open(name,'xb') as dest,wave.open(dest,'wb') as f:
                f.setparams((1,2,16000,0,'NONE',''))
                f.writeframes(b''.join(frames))
            print(name,len(frames))
