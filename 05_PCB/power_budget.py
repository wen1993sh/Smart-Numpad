"""PCB V1 design estimates. Run with Python 3, no dependencies."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
N = 19
CHANNEL_MA = 14.5
IDLE_MA = 1.0  # allowance, not a vendor-guaranteed maximum
ETA = 0.85
LOGIC_MA = 650
SYS_MIN = 3.0
USB_SYS = 4.3
USB_LIMIT = 90
RESERVE = 20

def rows():
    for mode, duty in [('rail_off',None),('black',0),('white_10',.10),
                       ('white_20',.20),('white_70',.70),('pulse_only',1)]:
        led = 0 if duty is None else N*(IDLE_MA+3*CHANNEL_MA*duty)+5
        power = (3.3*LOGIC_MA+5*led)/ETA/1000
        usb = 1000*power/USB_SYS
        yield (mode,led,power,1000*power/SYS_MIN,usb,USB_LIMIT-RESERVE-usb)

def read(name):
    with (ROOT/name).open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]

def check():
    gpio=read('GPIO-V1.csv')
    pins={int(r[0]):r[1] for r in gpio}
    assert len(pins)==len(gpio)==len(set(pins.values()))==30
    assert not set(pins)&{0,35,36,37,45,46}
    assert pins[3]=='CHG_EN2' and pins[41]=='GPIO41_SP'
    matrix=[cell for r in read('Matrix-V1.csv') for cell in r[1:]]
    assert len(set(matrix))==len(matrix)==N+1 and matrix[-1]=='ENC_SW'
    bom={r[0]:r[1] for r in read('BOM-V1.csv')}
    assert int(bom['LED01-LED19'])==N and int(bom['D01-D20'])==N+1
    assert 0 < ETA <= 1 and SYS_MIN>0
    assert list(rows())[0][-1]<0

if __name__=='__main__':
    check()
    with (ROOT/'Power-V1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['mode','LED_5V_mA','SYS_W','SYS_3V_mA','SYS_4V3_mA','USB100_margin_mA'])
        for name,*values in rows():
            out.writerow([name,*[round(v,3) for v in values]])
