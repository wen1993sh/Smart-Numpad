"""Draw saved bottom copper at U4 and U6, viewed from above."""
from check import obs, q, ps, Point
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1950,1090),'#f1f5fa')
d=ImageDraw.Draw(im)
def label(p,s,size,col='#1c3049'):
    d.text(p,s,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size),fill=col,anchor='lm')
palette={'SW5':'#f9ac46','GND':'#50c4b5','5V_LED':'#f08291','UV_REF':'#e7adff','SYS':'#ff7968','UV_IN':'#86b9ff'}
label((48,56),'R2    /    底层局部铜形（顶面透视）',36)
for j,(n,c) in enumerate(palette.items()):
    u=845+178*j
    d.ellipse((u,46,u+21,67),fill=c)
    label((u+32,56),n,22)
def panel(X,left,top,scale,labels):
    tile=Image.new('RGB',(910,728),'#122747')
    t=ImageDraw.Draw(tile)
    def pt(p):return (round((p[0]-left)*scale),round((p[1]-top)*scale))
    for kind in ('t','p','v'):
        for k,n,l,h,tag in obs:
            if l==1 or tag!=kind or h.distance(Point(left,top))*scale>1300:continue
            t.polygon([pt(p)for p in h.exterior.coords],fill=palette.get(n,'#566787'),outline='#fcffff' if kind=='p' else None,width=2)
            if kind=='v':
                x,y=pt(h.centroid.coords[0])
                r=round(.15*scale)
                t.ellipse((x-r,y-r,x+r,y+r),fill='#122747')
    im.paste(tile,(X,177))
    for key in labels:
        x,y=pt(ps[key][2].centroid.coords[0])
        d.text((X+x,177+y),key,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21),fill='#0d2640',anchor='mm')
    u=X+15
    d.line((u,873,u+scale//2,873),fill='white',width=4)
    label((u+scale//2+12,873),'0.5 mm',19,'white')
label((48,137),'01    U4 开关节点与地返回',28)
label((993,137),'02    U6 参考线和地护线',28)
panel(48,67.52,13.98,230,['U4.4','U4.5','U4.6'])
panel(993,42.0,25.02,176,['U6.4','U6.5','U6.6','R53.1','R53.2'])
label((48,951),'SW5 最窄段 0.38 mm，伸出焊盘约 0.09 mm',26)
label((993,951),'UV_REF 走线至 SYS 焊盘 0.594 mm，焊盘间 0.418 mm',26)
label((48,1031),'按 PCB 文件绘制，白框表示焊盘。未显示阻焊、器件外形与顶面走线。过孔中心以孔径 0.30 mm 示意。',23,'#50627d')
im.save(q/'Detail.png')
