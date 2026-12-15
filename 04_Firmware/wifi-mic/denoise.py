"""Causal 16 kHz mono PCM16 filter. 40 ms window, 10 ms hop, 30 ms delay."""
from pathlib import Path
import sys

try:
    import numpy as np
except ModuleNotFoundError:
    for directory in ('audio-deps','audio-libs'):
        sys.path.append(str(Path(__file__).resolve().parents[2]/'.local-test'/directory))
    import numpy as np


class Denoiser:
    delay = 480

    def __init__(self, gain=10):
        self.window = np.hanning(641)[:-1]
        f = np.fft.rfftfreq(640, 1/16000)
        self.eq = (1+1.1*np.clip((f-400)/900, 0, 1))/np.sqrt(1+(260/np.maximum(1,f))**8)
        self.history = np.zeros(640)
        self.overlap = np.zeros(640)
        self.noise = np.ones(321)
        self.snr = np.ones(321)
        self.ticks = 0
        self.level = 15.
        self.scale = gain/10
        self.reference = []

    def _step(self, x):
        self.history[:-160] = self.history[160:]
        self.history[-160:] = x
        spectrum = np.fft.rfft(self.window*self.history)
        power = np.abs(spectrum)**2
        self.ticks += 1
        # Ignore startup transients, then estimate a quiet spectrum.
        if 25 <= self.ticks <= 180:
            self.reference.append(power)
            if self.ticks == 25 or self.ticks % 10 == 0:
                self.noise = np.maximum(1., np.mean(self.reference,axis=0))
            if self.ticks == 180:
                self.reference.clear()
        elif self.ticks > 180:
            # Slow tracking, cap large speech excursions.
            self.noise += .001*(np.minimum(power, 3*self.noise)-.95*self.noise)
            self.noise = np.maximum(1., self.noise)
        ratio = np.minimum(power/self.noise, 1000)
        ratio = np.convolve(ratio,[.1,.2,.4,.2,.1],'same')
        self.snr = .55*self.snr + .45*ratio
        mask = .1+.9*np.clip((self.snr-1.75)/(self.snr+1),0,1)
        self.overlap += self.window*np.fft.irfft(spectrum*self.eq*mask)/1.5
        y = self.overlap[:160].copy()
        self.overlap[:-160] = self.overlap[160:]
        self.overlap[-160:] = 0
        # Slow recovery and bounded gain prevent pumping during pauses.
        rms = np.sqrt(np.mean(y*y))
        if self.ticks > 180 and rms > 24:
            target = np.clip(3500/rms, 3, 22)
            self.level += (.10 if target < self.level else .012)*(target-self.level)
        return 29000*np.tanh(y*self.level*self.scale/29000)

    def process(self, packet):
        if len(packet) != 640:
            raise ValueError('Expected 320 mono samples')
        x = np.frombuffer(packet,'<i2')
        y = np.concatenate((self._step(x[:160]),self._step(x[160:])))
        return np.rint(y).astype('<i2').tobytes()



if __name__ == '__main__':
    # The ESP-IDF interpreter can delegate DSP to the local NumPy interpreter.
    dsp = Denoiser(float(sys.argv[1]))
    sys.stdout.buffer.write(b'OK')
    sys.stdout.buffer.flush()
    while True:
        frame = sys.stdin.buffer.read(640)
        if not frame:
            break
        sys.stdout.buffer.write(dsp.process(frame))
        sys.stdout.buffer.flush()
