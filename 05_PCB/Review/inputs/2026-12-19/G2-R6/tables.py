from pathlib import Path
import json,csv,collections
base=Path('../G2-R4')
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def table(p):return list(csv.reader(Path(p).read_text('utf-8-sig').splitlines()))
def write(p,rows):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def parts(p):return {v['props']['Designator']:v for v in read(p)['components'].values()}
old=parts(base/'Numpad-V1.enet')
new=parts('Numpad-V1.enet')
for comp in [*old.values(),*new.values()]:comp['props'].pop('Channel ID',None)
chg={k for k in new if new[k]!=old.get(k)}
print(len(new),sorted(chg))
notes={'D21':'1 K 2 A 隔离','DZ1':'1 K 2 A 限压，核焊盘和漏电','J2':'1 BAT 2 GND 暂定，插合面、实物极性、额定与成品孔待核，禁接电','SW8':'1 ID 2 地，3/4 接地，核常开触点、在位行程和先断','RT1':'贴芯 TS，热耦合及防脱待核','RT2':'贴芯窗口，热耦合及防脱待核','U8':'DGK 顶视 1 OUTA 4 GND 7 OUTB 8 SYS，复核上电','U2':'1 TS，4 低有效充电许可，17 EP 接地，核热与启动','Q10':'1G 2S 3D，核栅压和漏电','Q11':'1G 2S 3D，核体二极管及拔包','C57':'U8 去耦，核偏压'}
b=table(base/'BOM.csv');a=table(base/'Assembly.csv')
bo={r[0]:r for r in b[1:]};ass={r[0]:r for r in a[1:]}
for k in sorted(chg):
 c=new[k];p=c['props'];pins=' / '.join(n+'='+(v['net'] or 'NC') for n,v in c['pinInfoMap'].items())
 note=notes.get(k,'核阻值、公差与温漂')
 row=[k,1,p['Value'],p['Manufacturer Part'],p['Supplier Part'],p['Footprint Name'],'JST PH 派生孔0.75' if k=='J2' else 'SOD123 引用D01，待核' if k=='DZ1' else '嘉立创库 '+p['Supplier Part'] if not k.startswith('Q') else 'R3 AOS Q9 同封装',p['Footprint'],pins,note,'R6 待审',p.get('Manufacturer',''),p.get('Selection',''),'候选待核']
 bo[k]=row
 ass[k]=[k,k,row[2],row[3],1,'插件' if k in ('RT1','RT2','J2') else 'SMT',note]
ass['BAT1']=['BAT1','J2','中顺芯 602096P 两线带保护板','1S 1200mAh 3.7V',1,'后装','待样品与保护参数，不投单']
ass['BATW']=['BATW','J2','随包原装插头和导线','PH2.0 反向两针，商品标注',1,'随包','禁止自行改线，极性、线规、端子待核']
write('BOM.csv',[b[0],*bo.values()]);write('Assembly.csv',[a[0],*ass.values()])
g=(base/'groups.py').read_text('utf8').replace('R4 pads','R5 pads').replace("len(groups)==44 and sum(map(len,groups.values()))==167","sum(map(len,groups.values()))==len(parts)-22").replace("items=[[",f"checks.update({notes!r})\nitems=[[").replace("first.startswith('R')","first.startswith('R') and not first.startswith('RT')").replace("167 purchase positions","183 purchase positions")
Path('groups.py').write_bytes(g.encode())
exec(compile(g,'groups.py','exec'),{'__file__':'groups.py'})
