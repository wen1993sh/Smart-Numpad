"""Live paired Wi-Fi audio to VB-CABLE. Ctrl+C stops reception."""
import argparse
import array
from collections import Counter
import math
import queue
import socket
import threading
import time

from cryptography.exceptions import InvalidTag
from receive import AESGCM, local, read_exact
from cable import Cable


class Voice:
    def __init__(self,gain):
        k=math.tan(math.pi*80/16000)
        self.b=1/(1+math.sqrt(2)*k+k*k)
        self.a1=2*(k*k-1)*self.b
        self.a2=(1-math.sqrt(2)*k+k*k)*self.b
        self.state=None
        self.gain=gain

    def process(self,packet):
        samples=array.array('h',packet)
        x1,x2,y1,y2=self.state or (samples[0],samples[0],0.,0.)
        for j,x in enumerate(samples):
            y=self.b*(x-2*x1+x2)-self.a1*y1-self.a2*y2
            x2,x1,y2,y1=x1,x,y1,y
            samples[j]=round(30000*math.tanh(self.gain*y/30000))
        self.state=x1,x2,y1,y2
        return samples.tobytes()


def pull(options,frames,stop,stats):
    aes=AESGCM((local/'pair.key').read_bytes())
    while not stop.is_set():
        voice=None
        try:
            ip=options.ip or (local/'board.ip').read_text().strip()
            with socket.create_connection((ip,45871),timeout=3) as sock:
                nonce=read_exact(sock,12)
                voice=options.processor(options.gain)
                sock.sendall(aes.encrypt(nonce+bytes(4),b'LIVE',None))
                prev=None
                for seq in range(1,2**31):
                    if stop.is_set():
                        return
                    raw=aes.decrypt(nonce+seq.to_bytes(4,'big'),read_exact(sock,656),None)
                    now=time.monotonic()
                    if prev is None:
                        stats['sessions']+=1
                        print('Receiving live audio',flush=True)
                        if not options.classic:
                            print('Calibrating: stay quiet for 2 seconds',flush=True)
                    else:
                        gap=round((now-prev)*1000)
                        stats['max_gap_ms']=max(stats['max_gap_ms'],gap)
                        stats['over60ms']+=int(gap>60)
                    prev=now
                    stats['received']+=1
                    data=voice.process(raw)
                    if seq==100 and not options.classic:
                        print('Ready to speak',flush=True)
                    try:
                        frames.put_nowait(data)
                    except queue.Full:
                        try:
                            frames.get_nowait()
                            stats['dropped']+=1
                        except queue.Empty:
                            pass
                        frames.put_nowait(data)
        except (OSError,EOFError,InvalidTag) as exc:
            stats['disconnects']+=1
            print('Retry:',type(exc).__name__,flush=True)
            stop.wait(1)
        finally:
            if hasattr(voice,"close"):
                voice.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ip')
    parser.add_argument('--seconds',type=int,default=0,help='0 runs until Ctrl+C')
    parser.add_argument('--gain',type=float,default=10)
    parser.add_argument('--buffer-ms',type=int,default=300)
    parser.add_argument('--classic', action='store_true', help='Original 80 Hz filter without noise reduction')
    args=parser.parse_args()
    if args.classic:
        args.processor=Voice
    else:
        try:
            from denoise import Denoiser
            args.processor=Denoiser
        except ModuleNotFoundError:
            from local_filter import LocalFilter
            args.processor=LocalFilter
    if not 0<args.gain<=32 or not 60<=args.buffer_ms<=1000 or args.seconds<0:
        parser.error('Invalid gain, buffer or duration')
    target=math.ceil(args.buffer_ms/20)
    frames=queue.Queue(target+10)
    stop=threading.Event()
    stats=Counter()
    cable=Cable()
    thread=threading.Thread(target=pull,args=(args,frames,stop,stats),daemon=True)
    thread.start()
    start=time.monotonic()
    playing=False
    report=start+5
    try:
        while not args.seconds or time.monotonic()-start<args.seconds:
            if not playing and frames.qsize()>=target:
                playing=True
            if playing and cable.depth()<4:
                try:
                    cable.put(frames.get_nowait())
                    stats['sent']+=1
                    continue
                except queue.Empty:
                    if not cable.depth():
                        stats['underruns']+=1
                        playing=False
            if time.monotonic()>=report:
                print('Stats',dict(stats),'queued',frames.qsize(),flush=True)
                report+=5
            time.sleep(.003)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        cable.close()
        thread.join(1)
        print('Stopped',dict(stats),flush=True)
    if not stats['sent']:
        raise SystemExit(1)


if __name__=='__main__':
    main()
