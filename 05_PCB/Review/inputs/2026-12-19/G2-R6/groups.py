"""Produce a procurement-indexed audit of actual R5 pads and native component bindings."""
from pathlib import Path
import csv,json,collections,math
root=Path(__file__).resolve().parent
def table(p):
    return list(csv.reader((root/p).read_text('utf-8-sig').splitlines()))[1:]
def write(p,rows):
    with (root/p).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
en=json.loads((root/'Numpad-V1.enet').read_text('utf-8-sig'))
parts={c['props']['Designator']:c for c in en['components'].values()}
pads=collections.defaultdict(set)
def mm(n):
    return round(n*.0254,4)
for f in sorted((root/'Numpad-V1').rglob('*.esch2')):
    for line in f.read_text('utf8').splitlines():
        if '"type":"DOCHEAD"' in line:
            uid=json.loads(line.split('||')[1].rstrip('|'))['uuid']
        if '"type":"PAD"' not in line:continue
        p=json.loads(line.split('||')[1].rstrip('|'))
        d=p['defaultPad']
        w,h=d.get('width'),d.get('height')
        if d['padType']=='POLYGON':
            z=[x for x in d['path'] if isinstance(x,(int,float))]
            w,h=(max(a)-min(a) for a in (z[::2],z[1::2]))
        hole=p.get('hole') or {}
        pads[uid].add((p['num'],mm(p['centerX']),mm(p['centerY']),mm(w),mm(h),p['padAngle'],d['padType'],
                       hole.get('holeType',''),mm(hole.get('width',0)),mm(hole.get('height',0)),p.get('relativeAngle',0)))
groups=collections.defaultdict(list)
for v in table('BOM.csv'):
    k=v[0]
    if k.startswith('TP'):continue
    assert parts[k]['props']['Supplier Part']==v[4]
    assert set(parts[k]['pinInfoMap'])<={p[0] for p in pads[v[7]]},k
    groups[v[3],v[4],v[5],v[7]].append(v)
assert sum(map(len,groups.values()))==len(parts)-22
checks={
'U1':'模组 41 脚含 EPAD；复核天线净空及焊膏',
'S1':'Omron 图 2 焊盘间距 3.4，0.8×1.7；图示 1/2 与库左右相反，常开无极性，确认外形',
'J1':'R1 固定槽；另核 A4/A9 和 B1/B12 清铜',
'J2':'R2 孔 1.00，孔距 2.50，四线顺序和成品孔待验',
'J3':'1×8、2.54；排针方向、插合高度及实物屏幕待对位',
'J4':'1×4、2.54；核线序，防串口适配器反供电',
'ESD1':'TI DRT 顶视旋转 180°，1 DP、2 DM、3 GND，1/2 中距 0.70',
'ESD2':'R2 采用 TI DPY0002A 0.30×0.50、跨距 0.70；确认商城映射',
'Q9':'AOS AO3400A 1G 2S 3D，2.5V 档，核焊趾和关断时序',
'Q1':'TWGMC 1G 2S 3D；低栅压导通、关断漏电未签',
'Q2':'TECH PUBLIC P管 1G 2S 3D，待核截止及体二极管',
'MIC1':'R1 分段地和声孔，停产余料、标准型SMT、下单复核',
'ENC1':'R4 固定槽1.50×4.10，五孔精度和试插待核',
'K01':'CPG151101S11 仅座孔，轴心与稳定器另验',
'D01':'SOD-123，1K 接 ROW、2A 接 KD，核来料阴极带',
'LED01':'仅 SK6812MINI-E-012 反贴，核底视、开槽及供料后缀',
'SWP':'两排跨 2.5、节距 2；2/5 公共端，ON 2-3、5-6，OFF 2-1、5-4，待实测',
'U2':'RGT0016C EP17 接地，核分窗、充电和热',
'U3':'R1 RNM0015A，保留局部缩窗及六个分窗，待生产稿',
'U4':'DRL0006A，核内侧余量及输入输出纹波',
'U5':'DBV 五脚，1 OE 低有效，关灯时须避免反供',
'U6':'TLV3012B 限 B 版，DBV 脚尖余量及 UV 门限待验证',
'U7':'DCU 八脚，6/7 接 C55，脉宽温漂和启动待测',
'L1':'XFL4020 1.5uH，核偏流、温升及高度',
'L2':'XEL4030 1uH，核偏流、温升及高度'}
checks.update({'D21': '1 K 2 A 隔离', 'DZ1': '1 K 2 A 限压，核焊盘和漏电', 'J2': '1 BAT 2 GND 暂定，插合面、实物极性、额定与成品孔待核，禁接电', 'SW8': '1 ID 2 地，3/4 接地，核常开触点、在位行程和先断', 'RT1': '贴芯 TS，热耦合及防脱待核', 'RT2': '贴芯窗口，热耦合及防脱待核', 'U8': 'DGK 顶视 1 OUTA 4 GND 7 OUTB 8 SYS，复核上电', 'U2': '1 TS，4 低有效充电许可，17 EP 接地，核热与启动', 'Q10': '1G 2S 3D，核栅压和漏电', 'Q11': '1G 2S 3D，核体二极管及拔包', 'C57': 'U8 去耦，核偏压'})
items=[['料号','商城','封装','UUID','数量','位号','初核与剩余条件','核对入口','工艺或实物签核']]
geom=[['商城','位号组','脚','Xmm','Ymm','宽mm','高mm','角度','形状','孔','孔宽mm','孔高mm','相对角']]
for (mpn,code,fp,uid),group in groups.items():
    first=group[0][0]
    refs=' '.join(v[0] for v in group)
    g=sorted(pads[uid],key=str)
    if first.startswith('R') and not first.startswith('RT'):
        z=mpn[7:-3]
        ohms=int(z[:-1])*10**(int(z[-1]) if z[-1]!='J' else -1)
        for v in group:
            val=v[2]
            expected=float(val[:-1])*{'k':1000,'M':1e6,'R':1}[val[-1]]
            assert math.isclose(ohms,expected) and fp=='R0603'
        msg=f'编码 {ohms:g} Ω，0603，核额定、精度及温漂'
    elif first.startswith('C'):
        val,case={'C15850':('10uF','C0805'),'C15849':('1uF','C0603'),'C14663':('100nF','C0603'),
                  'C1779':('4.7uF','C0805'),'C12891':('22uF','C1206')}[code]
        assert all(v[2]==val for v in group) and case==fp
        msg=val+' 容值与封装按基线核对，直流偏压、温漂及老化待核'
    else:
        msg=checks[first]
    items.append([mpn,code,fp,uid,len(group),refs,msg,'https://www.lcsc.com/product-detail/'+code+'.html','待核'])
    geom.extend([code,refs,*p] for p in g)
for i in range(1,21):
    n='D%02d'%i
    assert parts[n]['pinInfoMap']['1']['net'].startswith('ROW')
    assert parts[n]['pinInfoMap']['2']['net']=='KD%02d'%i
for i in range(1,20):
    pins=parts['LED%02d'%i]['pinInfoMap']
    assert [pins[p]['net'] for p in '1234']==['GND','PIX%02d'%i,'5V_LED','PIX%02d'%(i+1) if i<19 else '']
write('Groups.csv',items)
write('Pads.csv',geom)
print(len(items)-1,'groups / 183 purchase positions /',len(geom)-1,'pad rows. 20 diode and 19 LED nets checked.')
