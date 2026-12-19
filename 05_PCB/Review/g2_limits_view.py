"""Build a local geometry illustration, not a manufacturing layer."""
from pathlib import Path
from g2_limits import pads, holes, paste, coords, rect

out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 840" width="1120" height="840" font-family="Microsoft YaHei, sans-serif" fill="#18304a">']
emit=out.append
def label(x,y,s,size=16,bold=400):
    emit(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}">{s}</text>')
def block(x,y,w,h,color,r=0):
    emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
def dot(x,y,r,color,attrs=''):
    emit(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {attrs}/>')
def poly(path,color):
    pts=' '.join(f'{u:.5f},{v:.5f}' for u,v in coords(path))
    emit(f'<polygon points="{pts}" fill="{color}"/>')
def zoom(x,y,s):
    emit(f'<g transform="translate({x} {y}) scale({s} {-s})">')
def close():
    emit('</g>')
copper='#dc9844'
cream='#ebf0f5'
metal='#244863'
ink='#087e79'
block(0,0,1120,840,cream)
label(30,42,'Smart-Numpad   /   G2-R1     封装工艺复核',25,700)
label(30,71,'单位 mm · 各图独立放大 · 橙色为铜，青色为焊膏，红色为假设边界。仅作尺寸分析。')
for x,y,title in [(24,92,'J1    右侧定位孔与焊盘'),(570,92,'ENC1    机械脚圆端槽'),(24,457,'U3    长焊盘与锡膏分窗'),(570,457,'MIC1    声孔与四段接地环')]:
    block(x,y,526,350,'white',15)
    label(x+20,y+33,title,19,700)
cx,cy,r=max(holes['J1'])
zoom(290,333,112)
for p in pads['J1']:
    if p['num'] not in ['A12','B1','A9','B4','B5','A8']:continue
    x,y,w,h=rect(p)
    block(x-cx-w/2,y-cy-h/2,w,h,copper)
dot(0,0,r,metal)
for radius,style in [(r+.20,''),(r+.25,'stroke-dasharray=".04 .03"')]:
    dot(0,0,radius,'none',f'stroke="#b03232" stroke-width=".012" {style}')
close()
for p in pads['J1']:
    if p['num'] in ['A12','B1','A9','B4','B5','A8']:
        label(280+(rect(p)[0]-cx)*112,158,p['num'],12)
label(44,417,'实线为名义清铜，虚线为孔径上限。注意 B1 和 A9。',15)
zoom(830,262,72)
block(-.75,-1.5,1.5,3,metal,.75)
block(-.71,-1.46,1.42,2.92,cream,.71)
emit('<rect x="-.75" y="-1.3" width="1.5" height="2.6" fill="none" stroke="#b03232" stroke-width=".018" stroke-dasharray=".05 .04"/>')
close()
label(590,391,'虚线为原厂矩形孔轮廓，实际插脚截面未知。',15)
label(590,417,'深色为名义圆端槽，浅色为长宽均减 0.08 的情景。',15)
zoom(287,699,97)
for p in pads['U3']:
    if p['num'] not in ('9','10','11'):continue
    x,y,w,h=rect(p)
    block(x-w/2,y-h/2,w,h,copper)
    block(x-w/2+.05,y-h/2+.05,w-.1,h-.1,cream)
for path in paste['U3']:poly(path,ink)
close()
for i,n in enumerate(['11','10','9']):label(230+i*48.5,722,n,14)
label(44,743,'浅色为原设计露铜区，青色为六个独立开口。',15)
label(44,772,'开窗若改成与铜等大，原膏窗的面积占比约为 57%。',15)
zoom(743,627,127)
for p in pads['MIC1']:
    if p['num']=='3':poly(p['defaultPad']['path'],copper)
for path in paste['MIC1']:poly(path,ink)
cx,cy,r=holes['MIC1'][0]
dot(cx,cy,r,metal)
dot(cx,cy,r+.25,'none','stroke="#b03232" stroke-width=".012" stroke-dasharray=".04 .025"')
close()
label(590,750,'虚线为孔径上限下的同心清铜边界。',15)
label(590,777,'到膏窗内缘余量约 0.012，未计钻偏及套准误差。',15)
emit('</svg>')
Path(__file__).with_name('G2-Limits.svg').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
