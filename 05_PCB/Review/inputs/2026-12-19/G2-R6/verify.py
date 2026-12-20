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
import hashlib,re
for v in read('Validate.json'):
 assert v['summary']['error']==v['summary']['warning']==0
 assert hashlib.sha256((Path('Numpad-V1/sch/Schematic1')/v['file']).read_bytes()).hexdigest().upper()==v['sha256']
assert len(read('Save.json'))==8 and all(ok and not r['overlaps'] and not r['uncheckedComponents'] for _,ok,r in read('Save.json'))
assert len(new)==205 and old.keys()<=new.keys()
rules=read('Numpad-V1.enet')['designRule']
for n in 'CE_FEED TEMP_LO TEMP_HI COLD_OK HOT_OK TEMP_S CE_MID CHG_CE_N'.split():
 assert rules['netRule'].pop(n)==dict(net=n,ruleMap=dict(TrackPhysics=''))
assert rules==read(base/'Numpad-V1.enet')['designRule']
for k in old:
 a,b=old[k],new[k]
 for c in (a,b):c['props'].pop('Channel ID',None)
 if k not in ('J2','U2','R51','R52','R53','R64'):assert a==b,k
 if k not in ('J2','U2'): assert a['pinInfoMap']==b['pinInfoMap']
old['U2']['pinInfoMap']['4']['net']='CHG_CE_N'
assert old['U2']==new['U2']
expect=dict(J2='BAT GND',SW8='PACK_ID GND GND GND',RT1='TS GND',RT2='TEMP_S GND',U8='HOT_OK TEMP_LO TEMP_S GND TEMP_HI TEMP_S COLD_OK SYS',R70='SYS TEMP_S',C57='SYS GND',R71='SYS TEMP_HI',R72='TEMP_HI TEMP_LO',R73='TEMP_LO GND',Q10='HOT_OK CE_MID CHG_CE_N',Q11='COLD_OK PACK_ID CE_MID',R74='CE_FEED CHG_CE_N',D21='CE_FEED VBUS',DZ1='CHG_CE_N GND',R75='HOT_OK GND',R76='COLD_OK GND')
for k,n in expect.items():
 assert {i:v['net'] for i,v in new[k]['pinInfoMap'].items()}=={str(i):s for i,s in enumerate(n.split(),1)},k
endpoints={k+'-'+n:p['net'] for k,c in new.items() for n,p in c['pinInfoMap'].items() if p['net']}
prot={}
for group in re.findall(r'(?ms)^\(\n(.*?)^\)',Path('Protel.net').read_text('utf-8-sig')):
 net,*pins=group.strip().splitlines()
 for pin in pins:
  key=pin.split()[0]
  assert key not in prot
  prot[key]=net.strip()
assert prot==endpoints
print(len(new),'parts',sum(len(v['pinInfoMap']) for v in new.values()),'pins',len(prot),'connected',len(set(prot.values())),'nets. R4 delta and Protel OK')
bom={r[0]:r for r in table('BOM.csv')[1:]}
native={}
with open('BOM-client-UTF16.tsv',encoding='utf16') as f:
 for row in csv.DictReader(f,delimiter='\t'):
  for k in row['Designator'].split(','):native[k.strip()]=row
assert native.keys()==bom.keys()==new.keys()
asm=table('Assembly.csv')[1:]
assert len(asm)==len(set(x[0] for x in asm))==233 and {k for k in new if not k.startswith('TP')}<={x[1] for x in asm}
for k,r in bom.items():
 if k.startswith('TP'):continue
 assert r[7]==new[k]['props']['Footprint'] and r[3:5]==[native[k]['Manufacturer Part'],native[k]['Supplier Part']],k
 if k in expect:assert r[5]==native[k]['Footprint'],k
print('Native BOM and assembly checked')
prior={(r[1],r[5]):r for r in table(base/'ERC-disposition.csv')[1:]}
rows=[table(base/'ERC-disposition.csv')[0]]
for group in read('ERC.json')['items']:
 rule=group['rule']
 for x in group['primitives']:
  name=x['name'];k=x.get('designator',name.split('(')[0]);pid=x['primitiveId']
  if rule=='ATTRMATCHCODE':
   msg=' / '.join(bom[k][3:5])+'，原生 BOM 已对照，商城与自建符号匹配待复核'
   act='保留待审'
  else:msg,act=prior[rule,pid][6:]
  rows.append([len(rows),rule,group['type'],name,k,pid,msg,act])
write('ERC-disposition.csv',rows)
print(len(rows)-1,'ERC objects explained; gate',read('ERC.json')['gate'])
