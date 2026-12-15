"""Observe the EC11 on this bench without resetting the board."""
import argparse
import re
import serial
import time

parser=argparse.ArgumentParser()
parser.add_argument('--port',required=True)
parser.add_argument('--seconds',type=float,default=30)
parser.add_argument('--mode',choices=['+','-','0'])
parser.add_argument('--stop-after',type=int,default=0,help='Finish after this many steps')
opts=parser.parse_args()
with serial.Serial(None,115200,timeout=.25) as dev:
    dev.port=opts.port
    dev.dtr=dev.rts=False
    dev.open()
    dev.reset_input_buffer()
    dev.write(b'?')
    until=time.monotonic()+3
    while time.monotonic()<until:
        if b'NPAD1 ' in dev.readline():
            break
    else:
        raise SystemExit('Board did not answer')
    if opts.mode:
        dev.write(opts.mode.encode())
    print('Listening',flush=True)
    steps=[]
    until=time.monotonic()+opts.seconds
    while time.monotonic()<until:
        line=dev.readline().decode(errors='replace').strip()
        if 'DIAL:' in line or 'KEY:' in line:
            print(line,flush=True)
            match=re.search(r'step=(-?1) ',line)
            if match:
                steps.append(int(match[1]))
                if opts.stop_after and len(steps)>=opts.stop_after:
                    until=min(until,time.monotonic()+1.5)
    print('steps',len(steps),'net',sum(steps),'sequence',''.join('+' if x==1 else '-' for x in steps))
