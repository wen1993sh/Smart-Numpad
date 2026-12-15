"""Read only the board microphone. Run with --ping for a non-recording check."""
import argparse
import array
import math
import time
import wave
import zlib
from pathlib import Path

import serial


def capture(port):
    port.write(b'R')
    if port.readline().strip() != b'START':
        raise RuntimeError('Missing START')
    print('Recording 10 seconds...', flush=True)
    for i in range(20):
        line = port.readline().split()
        if len(line) != 2 or line[0] != b'PEAK':
            raise RuntimeError(line)
        print(f'{(i+1)/2:4.1f}s peak={int(line[1])}', flush=True)
    if port.readline().strip() != b'PCM':
        raise RuntimeError('Missing PCM')
    print('Recording stopped. Receiving PCM...', flush=True)
    port.timeout = 15
    data = port.read(320000)
    check = port.read(4)
    if len(data) != 320000 or check != zlib.crc32(data).to_bytes(4,'little'):
        raise RuntimeError(f'Length/CRC error ({len(data)} bytes)')
    return data


def save(data):
    path = Path(time.strftime('mic-%Y%m%d-%H%M%S.wav'))
    with path.open('xb') as stream, wave.open(stream,'wb') as wav:
        wav.setparams((1,2,16000,0,'NONE','not compressed'))
        wav.writeframes(data)
    samples = array.array('h', data)
    rms = [round(math.sqrt(sum(x*x for x in samples[i:i+16000])/16000),1)
           for i in range(0,len(samples),16000)]
    print(path.resolve(), 'CRC OK, RMS per second:', rms,
          'clipped:', sum(x in (-32768,32767) for x in samples))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('port')
    parser.add_argument('--ping', action='store_true')
    args = parser.parse_args()
    with serial.Serial(args.port,460800,timeout=2) as dev:
        time.sleep(1.5)
        dev.reset_input_buffer()
        dev.write(b'?')
        if dev.readline().strip() != b'MIC_READY':
            raise RuntimeError('Board not ready')
        print('MIC_READY', flush=True)
        if not args.ping:
            save(capture(dev))
