"""Receive one 10 s stream from the paired board, or ping without sampling."""
import argparse, array, socket, statistics, time, wave
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

local=Path(__file__).resolve().parents[2]/'.local-test'

def read_exact(sock,n):
    data=bytearray()
    while len(data)<n:
        block=sock.recv(n-len(data))
        if not block:
            raise EOFError('Incomplete frame')
        data.extend(block)
    return bytes(data)

def receive(ip,record):
    aes=AESGCM((local/'pair.key').read_bytes())
    with socket.create_connection((ip,45871),timeout=4) as sock:
        nonce=read_exact(sock,12)
        sock.sendall(aes.encrypt(nonce+bytes(4),b'MIC1' if record else b'PING',None))
        if not record:
            if read_exact(sock,2)!=b'OK':
                raise RuntimeError('Ping failed')
            print('PAIRED',ip)
            return
        frames=[]
        stamps=[time.monotonic()]
        for i in range(1,501):
            frames.append(aes.decrypt(nonce+i.to_bytes(4,'big'),read_exact(sock,656),None))
            stamps.append(time.monotonic())
    data=b''.join(frames)
    path=Path(time.strftime('mic-wifi-%Y%m%d-%H%M%S.wav'))
    with path.open('xb') as f,wave.open(f,'wb') as wav:
        wav.setparams((1,2,16000,0,'NONE',''))
        wav.writeframes(data)
    a=array.array('h',data)
    gaps=[round((b-a)*1000,1) for a,b in zip(stamps[1:],stamps[2:])]
    print(path, 'frames',len(frames),'elapsed',round(stamps[-1]-stamps[0],3),
          'largest_gap_ms',max(gaps),'gaps_over_60ms',sum(d>60 for d in gaps))
    print('peak',max(map(abs,a)),'clipped',sum(x in (-32768,32767) for x in a))
    print('RMS',[round(statistics.pstdev(a[i:i+16000])) for i in range(0,len(a),16000)])

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--record',action='store_true')
    args.add_argument('--ip')
    opts=args.parse_args()
    receive(opts.ip or (local/'board.ip').read_text().strip(),opts.record)
