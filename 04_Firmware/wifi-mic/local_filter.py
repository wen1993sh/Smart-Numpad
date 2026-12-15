"""Use installed NumPy in a second local interpreter if IDF lacks it."""
import os
from pathlib import Path
import subprocess


class LocalFilter:
    def __init__(self, gain):
        python = Path(os.environ['LOCALAPPDATA'])/'Programs/Python/Python312/python.exe'
        script = Path(__file__).with_name('denoise.py')
        self.child = subprocess.Popen(
            [str(python), '-I', str(script), str(gain)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW)
        if self.child.stdout.read(2) != b'OK':
            self.close()
            raise RuntimeError('Could not start local audio filter')

    def process(self, packet):
        self.child.stdin.write(packet)
        self.child.stdin.flush()
        result = self.child.stdout.read(640)
        if len(result) != 640:
            raise RuntimeError('Audio filter stopped')
        return result

    def close(self):
        self.child.stdin.close()
        self.child.stdout.close()
        try:
            self.child.wait(timeout=1)
        except subprocess.TimeoutExpired:
            self.child.kill()
            self.child.wait()
