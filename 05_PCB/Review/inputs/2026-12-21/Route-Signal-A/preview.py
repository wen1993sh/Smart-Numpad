"""Generate a copper overview from the verified PCB geometry."""
from check import q,obs,base,g,tr,via,ps,bb
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
@lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size)
bg='#f5f6f3'; ink='#153347'; copper='#173448'; grey='#516779'
im=Image.new('RGB',(2280,1850),bg)
d=ImageDraw.Draw(im)
def text(x,y,s,size=26,c=ink):
 d.text((x,y),s,fill=c,font=font(size),anchor='lm')
text(68,68,'Smart Numpad    /    V1    第四阶段信号试布 A',46)
text(1760,74,'2026.12.21    ·    未完成',27,grey)
pal={'矩阵':'#5de2a4','PIX / BUF':'#f4d34c','LCD':'#75c7ff','MIC':'#ffa47d','USB':'#da95ef','电源':'#e47585','GND':'#94a8bc','其他':'#b0a4f0'}
def color(n):
 if not n:return '#91a2aa'
 if n.startswith(('KD','ROW','COL')):return pal['矩阵']
 if n.startswith(('PIX','RGB_DATA','BUF')):return pal['PIX / BUF']
 if n.startswith(('LCD','MIC')):return pal[n[:3]]
 if n in ('DM','DP','USB_DP','USB_DM','CC1','CC2'):return pal['USB']
 if n in ('BAT','SYS','3V3','5V_LED','VBUS'):return pal['电源']
 return pal.get(n,pal['其他'])
for i,(k,c) in enumerate(pal.items()):
 x=70+i*270
 d.rounded_rectangle((x,137,x+49,151),radius=7,fill=c)
 text(x+65,144,k,25)
def draw(side,X,Y,w,h,ux,uy,r):
 tile=Image.new('RGB',(w,h),bg);a=ImageDraw.Draw(tile)
 def pt(x,y):return (round((x-ux)*r),round((y-uy)*r))
 def disk(x,y,rad,c):
  x,y=pt(x,y);z=round(rad*r);a.ellipse((x-z,y-z,x+z,y+z),fill=c)
 a.polygon([pt(*p) for p in g['out']],fill=copper)
 for k,n,l,b,tag in obs[:base]:
  if l and side!=l:continue
  if tag in ('z','s') and k!='edge':
   pts=[pt(*p)for p in b.exterior.coords]
   a.polygon(pts,fill=bg if tag=='s' else '#303b4a',outline='#e78e75' if tag=='z' else None,width=2)
 for n,l,t,x,y,u,v in tr:
  if l!=side:continue
  col=color(n)
  a.line([pt(x,y),pt(u,v)],fill=col,width=max(2,round(t*r)))
  for p in ((x,y),(u,v)):disk(*p,t/2,col)
 for k,(n,l,b) in ps.items():
  if l and l!=side:continue
  x,y,u,v=b.bounds
  a.rounded_rectangle([pt(x,y),pt(u,v)],radius=max(1,round(r*.08)),fill=color(n) if n else '#adc6c8',outline='#92afb7')
  if not l:disk((x+u)/2,(y+v)/2,min(v-y,u-x)*.22,copper)
 for n,x,y,hole,dia in via:
  disk(x,y,dia/2,color(n));disk(x,y,hole/2,'#0c1922')
 im.paste(tile,(X,Y))
for s,x in [(1,70),(2,1187)]:
 text(x,223,'01    顶层' if s==1 else '02    底层   /   同向透视',30)
 draw(s,x,270,1018,1279,10,3,9)
 for j,label in enumerate(['U1  引出区','LED17  支路']):
  yy=627+j*410
  text(x,yy,label,24)
  if not j:draw(s,x,yy+37,244,254,10,3,8)
  else:draw(s,x,yy+37,244,150,55,136,20)
  if j:
   text(x,yy+224,'LED18  支路',24)
   draw(s,x,yy+257,244,132,93,39,20)
d.line((70,1602,2206,1602),fill='#bbc9ce',width=2)
text(70,1660,'100 / 115  网络连通       1,665  有效线段       307  过孔       23  锁定区',34)
text(70,1732,'整板 DRC 未通过    ·    15 个网络待连通    ·    U3、J1 共 4 项封装间距报警    ·    地铜尚未铺设',28,grey)
text(70,1793,'按 PCB 坐标绘制，焊盘与孔形简化，橙色轮廓含钢丝镜像预留。仅供布线复核。',23,grey)
im.save(q/'Preview.png')
