"""逻辑需求模型。与 EDA 仿真、时序证明和实测分开。"""
import csv
from itertools import product
from pathlib import Path

here = Path(__file__).resolve().parent
with (here.parent / "inputs/2026-12-17/V1.6/BOM.csv").open(encoding="utf-8-sig") as f:
    nets = {row[0]: row[8] for row in csv.reader(f)}
for part, pin in [("U2", "5=USB_LIM2 / 6=USB_LIM1"), ("Q6", "1=VBUS"),
                  ("U7", "2=CHG_EN2"), ("U8", "2=CHG_EN1"),
                  ("RCC1", "1=CC1"), ("RCC2", "1=CC2")]:
    assert pin in nets[part], (part, pin)

def target(vbus, cc, bat_ok, on, configured, activity):
    # cc 表示当前公告，未知状态不授权。activity 表示尚未超时。
    high = vbus and cc in ("1.5A", "3A")
    pc = vbus and cc == "default"
    main = bat_ok and (on or pc)
    allow = high or (pc and main and configured and activity)
    return int(main), "absent" if not vbus else ("00" if allow else "11")

cases = list(product((0, 1), ("unknown", "default", "1.5A", "3A"),
                     (0, 1), (0, 1), (0, 1), (0, 1)))
rows = []
for inputs in cases:
    vbus, cc, bat, on, cfg, live = inputs
    main, mode = target(*inputs)
    assert mode not in ("01", "10")
    if not bat:
        assert not main
    if not vbus:
        assert main == (on and bat) and mode == "absent"
    elif cc == "unknown":
        assert mode == "11"
    elif cc == "default":
        assert main == bat and (mode == "00") == bool(bat and cfg and live)
    else:
        assert mode == "00" and main == (bat and on)
    rows.append((*inputs, main, mode))
with (here / "states.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow("VBUS CC BAT_OK ON CONFIG_VALID ACTIVITY MAIN EN2_EN1".split())
    writer.writerows(rows)
print(len(rows), "target states checked; no hardware or timing claim")
