import os, re, struct, sys, time, zlib
from pathlib import Path
import tkinter as tk
from tkinter import ttk
import argparse
parser = argparse.ArgumentParser()
parser.add_argument('--port', required=True, help='USB UART serial port')
args=parser.parse_args()
import serial

local = Path(__file__).resolve().parents[2] / '.local-test'
local.mkdir(exist_ok=True)
root=tk.Tk()
root.title('Smart Numpad · Wi-Fi 配网')
root.attributes('-topmost',True)
root.geometry('+400+240')
panel=ttk.Frame(root,padding=22)
panel.pack()
def label(s):
    ttk.Label(panel,text=s).pack(anchor='w',pady=4)
label('请输入和电脑同一局域网的 2.4 GHz Wi-Fi 名称')
ssid=ttk.Entry(panel,width=50)
ssid.pack()
label('Wi-Fi 密码')
pwd=ttk.Entry(panel,width=50,show='*')
pwd.pack()
label(f'通过 {args.port} 写入开发板，断电后保留。板上存储未加密。')
label('本机仅保存配对密钥和设备地址。请勿把密码发到聊天。')
status=tk.StringVar()
ttk.Label(panel,textvariable=status).pack(pady=8)
def report(msg):
    status.set(msg)
    root.update_idletasks()

def connect():
    name,secret=ssid.get().encode(),pwd.get().encode()
    if not (1<=len(name)<=32 and 8<=len(secret)<=63):
        report('请检查名称及密码长度（密码 8 到 63 字节）')
        return
    button.state(['disabled'])
    try:
        report('正在检查开发板…')
        with serial.Serial(args.port,115200,timeout=.5) as s:
            time.sleep(1.3)
            s.reset_input_buffer()
            s.write(b'?')
            if b'NPAD1 ' not in s.read(2048):
                report('未识别到无线测试固件，请重试')
                return
            key=os.urandom(32)
            data=struct.pack('32s64s32s',name,secret,key)
            s.write(b'!'+data+struct.pack('<I',zlib.crc32(data)))
            if b'SAVED' not in s.read(2048):
                report('未收到写入确认，请重试')
                return
            (local/'pair.key').write_bytes(key)
            report('已写入，等待路由器分配地址…')
            time.sleep(2)
            for _ in range(25):
                s.write(b'?')
                match=re.search(rb'NPAD1 ([0-9.]+)',s.read(4096))
                if match and match[1]!=b'0.0.0.0':
                    ip=match[1].decode()
                    (local/'board.ip').write_text(ip)
                    print('CONNECTED',flush=True)
                    pwd.delete(0,'end')
                    report('连接成功，窗口即将关闭')
                    root.after(1800,root.destroy)
                    return
                time.sleep(.3)
            report('未获取地址，请检查名称、密码以及 2.4 GHz 支持')
    except Exception as e:
        report('连接错误 '+type(e).__name__)
    finally:
        button.state(['!disabled'])
button=ttk.Button(panel,text='写入并连接',command=connect)
button.pack()
ssid.focus_set()
root.mainloop()
