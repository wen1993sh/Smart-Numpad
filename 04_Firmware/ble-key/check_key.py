"""Local focused-window test. Only count keypad 1 or End, never log typed text."""
import tkinter as tk
root = tk.Tk()
root.title('Smart Numpad · 单键测试')
root.geometry('540x240')
root.attributes('-topmost', True)
label = tk.Label(root,font=('Microsoft YaHei',15),text='请打开 Num Lock，再按红轴 5 次')
label.pack(pady=20)
count = tk.StringVar(value='按下 0    松开 0')
tk.Label(root,font=('Microsoft YaHei',20),textvariable=count).pack()
tk.Label(root,text='窗口内只检测小键盘 1 和 End，完成后自动关闭').pack(pady=16)
down=up=wrong=0
held=False
def event(e):
    global down,up,wrong,held
    if e.keycode not in (97,35) and e.keysym not in ('KP_1','KP_End'):
        return
    pressing=e.type == tk.EventType.KeyPress
    if pressing==held:
        return
    held=pressing
    if pressing:
        down+=1
        if e.keycode==35 or e.keysym=='KP_End':
            wrong+=1
            label.config(text='收到 End，请打开 Num Lock')
        else:
            label.config(text='收到小键盘 1')
    else:
        up+=1
    count.set(f'按下 {down}    松开 {up}')
    print('keypad count',down,up,'end',wrong,flush=True)
    if up>=5 and down==up:
        label.config(text='完成，请停止按键')
        root.after(3500,root.destroy)
root.bind('<KeyPress>',event)
root.bind('<KeyRelease>',event)
root.after(300,root.focus_force)
root.after(90000,root.destroy)
root.mainloop()
