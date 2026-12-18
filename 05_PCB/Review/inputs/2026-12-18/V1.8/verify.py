"""Run from this package with Python 3.10+ inside the repository."""
from pathlib import Path
import json, csv, re, hashlib,zipfile
from collections import defaultdict
d=Path(__file__).resolve().parent
b=d.parents[3]
def txt(p):return (d/p).read_text(encoding='utf-8-sig')
def read(n):return json.loads(txt(n))
def table(p):return list(csv.reader(txt(p).splitlines()))[1:]
def write(p,rows):
 with (d/p).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
a={i['props']['Designator']:i for i in read('Numpad-V1.enet')['components'].values()}
assert len(a)==189
pins={r:{n:p['net'] for n,p in v['pinInfoMap'].items()} for r,v in a.items()}
allpins={r+'-'+n:v for r,x in pins.items() for n,v in x.items() if v}
prot={}
for grp in re.findall(r'(?ms)^\(\n(.*?)^\)',txt('Protel.net')):
 lines=grp.strip().splitlines()
 for l in lines[1:]:
  p=l.split()[0]
  assert p not in prot,p
  prot[p]=lines[0].strip()
assert prot==allpins,(set(prot.items())^set(allpins.items()))
print('Protel2 = enet',len(prot),'connections',len(set(prot.values())),'nets')
def verify(r,seq,val=None):
 nets=seq.replace('-','').split() if '-' not in seq else [n if n!='-' else '' for n in seq.split()]
 assert all(pins[r][str(i)]==n for i,n in enumerate(nets,1)),r
 if val:assert a[r]['props']['Value']==val,r
pads='39 38 15 4 5 6 7 12 17 18 19 20 21 22 8 9 10 11 13 14 23 31 32 33 34 35 37 36 24 25'.split()
gp='1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 38 39 40 41 42 43 44 47 48'.split()
rows=[['GPIO','U1 pad','expected','actual']]
for g,n,_ in table(b/'GPIO-V1.csv'):
 p=pads[gp.index(g)];actual=pins['U1'][p];assert n==actual;rows.append([g,p,n,actual])
assert len(rows)==31
write('GPIO-check.csv',rows)
for p,n in [('1','GND'),('2','3V3'),('3','EN'),('27','BOOT'),('40','GND'),('41','GND')]:assert pins['U1'][p]==n
rows=[['key','COL','switch','A','diode','K']]
for i,row in enumerate(table(b/'Matrix-V1.csv')):
 for j,key in enumerate(row[1:]):
  k='%02d'%(i*4+j+1);col='COL'+str(j);kd='KD'+k
  if k=='20':
   assert pins['ENC1']==dict(A='ENC_A',B='ENC_B',C='GND',D=col,E=kd) and key=='ENC_SW'
  else:verify('K'+k,col+' '+kd,key)
  verify('D'+k,row[0]+' '+kd,'4148W')
  assert a['D'+k]['pinInfoMap']['1']['name']=='K'
  rows.append([key,col,'K'+k if k!='20' else 'ENC1.D/E',kd,'D'+k,row[0]])
write('Matrix-check.csv',rows)
for i in range(1,20):
 k='%02d'%i
 verify('LED'+k,'GND PIX'+k+' 5V_LED '+('PIX%02d'%(i+1) if i<19 else '-'))
 verify('CLED'+k,'5V_LED GND','100nF')
for r,seq in {'U2':'TS BAT BAT GND BQ_EN BQ_EN - GND - SYS SYS ILIM VBUS - - ISET GND','U3':'SYS - VAUX GND FB3 - 3V3 3V3 LX2 GND LX1 SYS SYS EN_3V3 GND','U4':'FB5 EN_LED SYS GND SW5 5V_LED','U5':'LED_OEN RGB_DATA GND BUF 5V_LED','SWP':'OFF_REQ BAT_OK EN_3V3 - RGB_EN EN_LED - -','J2':'BAT TS GND PACK_ID','J3':'GND 3V3 LCD_SCLK LCD_MOSI LCD_RST LCD_DC LCD_CS LCD_BLK','J4':'GND UART_TX UART_RX 3V3','MIC1':'MIC_WS GND GND MIC_BCLK 3V3 MIC_SD','ESD1':'DP DM GND','Q1':'VBUS GND VBUS_DET','S1':'EN GND','S2':'BOOT GND'}.items():verify(r,seq)
for row in """R1 3V3 EN 10k
C3 EN GND 1uF
R2 3V3 BOOT 10k
REN1 GPIO41_SP GND 10k
REN2 CHG_EN2 GND 10k
RSET ISET GND 3.01k
RILIM ILIM GND 4.32k
R31 3V3 FB3 470k
R32 FB3 GND 150k
R41 5V_LED FB5 732k
R42 FB5 GND 100k
L1 LX1 LX2 1.5uH
L2 SYS SW5 1uH
R9 RGB_EN GND 100k
R8 EN_LED GND 100k
R7 EN_3V3 GND 100k
R3 3V3 VBUS_DET 47k
R5 RGB_DATA GND 100k
R6 BUF PIX01 330R
C5 5V_LED GND 100nF
RMIC1 MIC_SD GND 100k
CMIC1 3V3 GND 100nF
RCC1 CC1 GND 5.1k
RCC2 CC2 GND 5.1k
RDP DP USB_DP 22R
RDM DM USB_DM 22R""".splitlines():
 r,p,q,v=row.split();verify(r,p+' '+q,v)
for s in 'AB':
 for i,n in zip([1,4,5,6,7,8,9,12],['GND','VBUS','CC1' if s=='A' else 'CC2','DP','DM','','VBUS','GND']):assert pins['J1'][s+str(i)]==n
for i,n in enumerate('VBUS BAT SYS 3V3 5V_LED GND BAT_SENSE'.split(),1):verify('TP'+str(i),n)
print('GPIO 30, matrix 20, LEDs 19 + 19 capacitors, power, USB, I2S, SPI, switches and TP nets OK')
fp=defaultdict(set)
for f in (d/'Numpad-V1').rglob('*.esch2'):
 assert f.read_bytes()==(b/f.relative_to(d)).read_bytes()
 for l in f.read_text(encoding='utf8').splitlines():
  if l.endswith("||"):continue  # editor deletion record
  x,y=map(json.loads,l.rstrip('|').split('||',1))
  if x['type']=='DOCHEAD':u=y['uuid']
  if x['type']=='PAD':fp[u].add(y['num'])
bom={}
for row in csv.DictReader(txt('BOM-native.tsv').splitlines(),delimiter='\t'):
 for r in row['Designator'].split(','):
  assert r not in bom
  bom[r]=row
assert set(bom)==set(pins)
print('BOM = enet',len(bom),'refs')
for r,c in a.items():
 u=c['props']['Footprint']
 assert u and set(pins[r])<=fp[u],(r,set(pins[r])-fp[u])
 if fp[u]-set(pins[r]):print('extra pads',r,fp[u]-set(pins[r]))
print('pad numbers checked; mechanical fit, stock, electrical ratings not inferred')
print('ERC strict gate:',read('ERC.json')['gate'])
for t in read('ERC.json')['items']:print(t['rule'],t['type'],len(t['primitives']))


prev=read('../../2026-12-17/V1.7/Numpad-V1.enet')['components']
old={c['props']['Designator']:{k:v['net'] for k,v in c['pinInfoMap'].items()} for c in prev.values()}
assert pins==old, [r for r in pins if pins[r]!=old.get(r)]
for line in """Q7 OFF_REQ GND BAT_SENSE
R63 OFF_REQ GND
U6 BAT_OK GND UV_IN UV_REF UV_REF SYS
Q2 ADC_GATE BAT ADC_SRC
Q3 3V3 GND ADC_GATE
Q4 OE_DELAY GND LED_OEN
R51 BAT UV_IN
R52 UV_IN GND
R53 BAT_OK UV_IN
C51 UV_IN GND
C52 SYS GND
R54 BAT ADC_GATE
R55 ADC_SRC ADC_DIV
R56 ADC_DIV GND
R57 ADC_DIV BAT_SENSE
C53 BAT_SENSE GND
R58 5V_LED LED_OEN
R59 5V_LED OE_DELAY
C54 OE_DELAY GND
R60 PIX01 GND
R61 5V_LED GND
ESD2 VBUS GND
ESD3 CC1 GND
ESD4 CC2 GND""".splitlines():verify(*line.split(' ',1))
assert set(pins['MIC1'])==set('123456')
assert bom['MIC1']['Supplier Part']=='C5656610' and bom['MIC1']['Manufacturer Part']=='ICS-43434'
assert [a['MIC1']['pinInfoMap'][str(i)]['name'] for i in range(1,7)]==['WS','LR','GND','SCK','VDD','SD']
with zipfile.ZipFile(d/'Numpad-V1.zip') as z:
 assert len(z.namelist())==7 and all(z.read(f)==(d/'PNG'/Path(f).name).read_bytes() for f in z.namelist())
for path in (d/'Numpad-V1').rglob('*'):
 if path.is_file():assert path.read_bytes()==(b/path.relative_to(d)).read_bytes()
print('MIC1 ICS-43434 C5656610 pinout OK; V1.7 delta checked; source and PNG snapshots OK')

assert (d/'BOM-client-UTF16.tsv').read_text(encoding='utf16')==txt('BOM-native.tsv')
for r,v in bom.items():
 if r.startswith('TP'):continue
 for key in ('Manufacturer Part','Supplier Part'):
  assert v[key] and v[key]==a[r]['props'][key],(r,key)
 if r.startswith('LED'):assert (v['Supplier Part'],v['Value'])==('C5149201','SK6812MINI-E-012')
asm={l[0]:l for l in table('Assembly.csv')}
assert len(asm)==len(table('Assembly.csv'))
for i in range(1,20):
 k='%02d'%i
 for stem in ['X','AX','CAP']:
  assert asm[stem+k][1]=='K'+k and asm[stem+k][4]=='1'
 assert asm['X'+k][3]=='CPG151101S11'
assert {l[1] for l in asm.values() if l[0].startswith('STAB')}=={'K16','K17','K18'}
assert {l[1] for l in asm.values() if l[1]!='-'}=={k for k in bom if not k.startswith('TP')}
print('167 BOM parts with MPN and code; 22 TP excluded; 19 switches + 19 sockets + 19 caps and 3 stabilizers mapped')
ev=[(t['rule'],t['type'],x['name'],x['primitiveId']) for t in read('ERC.json')['items'] for x in t['primitives']]
assert ev==[(l[1],l[2],l[3],l[5]) for l in table('ERC-disposition.csv')]
assert len(ev)==165 and sum(x[1]=='warn' for x in ev)==130 and sum(x[:2]==('Ground-IN','error') for x in ev)==35
for f in (d/'Numpad-V1').rglob('*.esch2'):
 v=read(f.stem+'-validate.json')['value']
 assert not v['summary']['error'] and not v['summary']['warning'] and v['input']['bytes']==f.stat().st_size
print('35 error objects + 130 warnings mapped; all schematic file validation reports checked')

from pin_model import model
from collections import Counter,defaultdict
rules=read("Rules.json")
assert len(rules)==105 and all(x['enforce'] for x in rules.values())
assert rules['OUT-OUT']['level']==1 and rules['Ground-IN']['level']==1
write("Rules.csv",[['Rule','Level','Enforce']]+[[k,v['level'],v['enforce']] for k,v in rules.items()])
for c in prev.values():
 v=c['props']
 for field in ('Footprint','Supplier Part','Manufacturer Part','Value'):
  assert v.get(field)==a[v['Designator']]['props'].get(field)
types={(r,n):t for r,n,t in model(d/'Numpad-V1')}
assert set(types)=={(r,n) for r in pins for n in pins[r]}
write('Pins.csv',[['ref','pin','name','type','net']]+[[r,n,a[r]['pinInfoMap'][n]['name'],t,pins[r][n]] for (r,n),t in types.items()])
sets=defaultdict(lambda:defaultdict(list))
for (r,n),t in types.items():
 net=pins[r][n]
 if net:sets[net][t].append(r+'.'+n)
notes={'3V3':'U3.7/8 同一稳压输出','SYS':'U2.10/11 同一系统输出','VBUS':'J1 外部供电','5V_LED':'U4.6 升压输出','BAT':'电池与 U2 双向','VAUX':'U3 内部稳压，仅接电容','GND':'公共地，四个固定低输入见处置表','PIX01':'U5.Y 经 R6','ADC_SRC':'Q2 高侧受控开关','EN_3V3':'SWP 从 BAT_OK 切入','EN_LED':'SWP 从 RGB_EN 切入','OFF_REQ':'SWP 从 BAT_OK 切入','UART_RX':'外部调试器输出','MIC_SD':'MIC1 三态输出','BUF':'U5 三态输出','PACK_ID':'包端接地','ENC_A':'编码器触点，固件上拉','ENC_B':'编码器触点，固件上拉','SW5':'升压开关节点','LX1':'电感端','LX2':'电感端'}
up=set('R1 R2 R3 R54 R58 R64 R66'.split())
down=set('R5 R7 R8 R9 R60 R63 R69 REN1 REN2 RMIC1 RCC1 RCC2'.split())
cols=['OUT','Open Collector','IN','BI','Power','Ground','Passive']
data=[['net',*cols,'上拉','下拉或终端','说明']]
for net,s in sorted(sets.items()):
 assert len(s['OUT'])<=1 and not (s['OUT'] and s['Open Collector']),net
 rs={x.split('.')[0] for x in s['Passive']}
 def bias(group):return ' '.join(sorted(r for r in rs&group if net not in ('3V3','GND','BAT','SYS','5V_LED')))
 note=notes.get(net,'列固件上拉' if net.startswith('COL') else '行低或高阻' if net.startswith('ROW') else '')
 data.append([net,*[' '.join(s[t]) for t in cols],bias(up),bias(down),note])
assert len(data)==108 and len(allpins)==510
write('Nets.csv',data)
assert set(sets['GND']['IN'])=={'MIC1.2','U2.4','U3.15','U7.1'}
def warnings(q):
 return Counter((t['rule'],x['sheet'],x['primitiveId']) for t in q['items'] if t['type']=='warn' for x in t['primitives'])
assert warnings(read('ERC.json'))==warnings(read('../../2026-12-17/V1.7/ERC.json'))
print('107 nets checked for direct multiple OUT and OUT/OD; 105 rules enabled; previous warnings matched',Counter(types.values()))
