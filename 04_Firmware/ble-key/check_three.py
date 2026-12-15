"""Count only keypad 1, 2 and + in the focused test window."""
import tkinter as tk

root=tk.Tk()
root.title('Smart Numpad · 三键测试')
root.geometry('690x310')
root.attributes('-topmost',True)
hint=tk.Label(root,font=('Microsoft YaHei',15),text='打开 Num Lock，依次按绿夹、黑夹、蓝夹，共 3 轮')
hint.pack(pady=20)
row=tk.Frame(root)
row.pack()
pad={97:'1',98:'2',107:'+'}
counts={key:[0,0] for key in pad}
held=set()
labels={}
order=[]
for i,(key,name) in enumerate(pad.items()):
    box=tk.Frame(row,padx=8)
    box.grid(row=0,column=i)
    tk.Label(box,text=name,font=('Consolas',28,'bold')).pack()
    labels[key]=tk.Label(box,text='按下 0   松开 0',font=('Microsoft YaHei',13),width=16,bg='#e9eff4',pady=14)
    labels[key].pack()
status=tk.Label(root,font=('Consolas',18))
status.pack(pady=20)
done=False

def event(e):
    global done
    if done:
        return
    k=e.keycode
    if k in (35,40):
        hint.config(text='当前是导航键，请先打开 Num Lock')
        return
    if k not in pad:
        return
    down=e.type==tk.EventType.KeyPress
    if down==(k in held):
        return
    if down:
        held.add(k)
        order.append(pad[k])
    else:
        held.remove(k)
    counts[k][0 if down else 1]+=1
    a,b=counts[k]
    labels[k].config(text=f'按下 {a}   松开 {b}',bg='#8ce5c4' if down else '#e9eff4')
    status.config(text=' '.join(order[-12:]))
    print(pad[k],a,b,flush=True)
    if not held and all(x[1]>=3 for x in counts.values()):
        done=True
        print('sequence',''.join(order),flush=True)
        hint.config(text='已完成，请停止按键')
        root.after(3500,root.destroy)

root.bind('<KeyPress>',event)
root.bind('<KeyRelease>',event)
root.after(250,root.focus_force)
root.after(120000,root.destroy)
root.mainloop()
