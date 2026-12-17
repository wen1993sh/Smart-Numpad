from pathlib import Path
import csv,json,collections
out=Path(__file__).resolve().parent
d=out.parent/'inputs/2026-12-17/V1.7'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
rules=read(out/'Rules.json')
assert len(rules)==105
def write(name,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f: csv.writer(f,lineterminator='\n').writerows(rows)
write('Rules.csv',[['rule','level','enforce']]+[[k,v['level'],v['enforce']] for k,v in rules.items()])
a,b=read(d/'ERC.json'),read(out/'ERC-repeat.json')
def results(r):return collections.Counter((i['rule'],i['type'],p['sheet'],p['primitiveId']) for i in r['items'] for p in i['primitives'])
assert a['gate']==b['gate']==False and results(a)==results(b)
print('ERC match',sum(results(a).values()),'rules',collections.Counter(v['enforce'] for v in rules.values()),rules['BI-BI'])
rows=[['page','ref','pin','type','net']]
nets={c['props']['Designator']:c['pinInfoMap'] for c in read(d/'Numpad-V1.enet')['components'].values()}
for f in sorted((d/'Numpad-V1').rglob('*.esch2')):
 types=collections.defaultdict(dict);parts={};refs={}
 for l in f.read_text('utf8').splitlines():
  if not l.strip() or l.endswith('||'):continue
  h,t=map(json.loads,l.rstrip('|').split('||'))
  if h['type']=='COMPONENT':parts[h['id']]=t['partId']
  if h['type']!='ATTR':continue
  if t.get('key')=='Designator' and t['parentId'] in parts:refs[t['parentId']]=t['value']
  if t.get('key') in ('Pin Type','Pin Number'):types[t['partId'],t['parentId']][t['key']]=t['value']
 for uid,r in refs.items():
  for (part,pin),v in types.items():
   if part==parts[uid]:
    n=v['Pin Number'];rows.append([f.stem,r,n,v.get('Pin Type','?'),nets[r][n]['net']])
print(len(set(x[1] for x in rows[1:])),collections.Counter(x[3] for x in rows[1:]),sum(bool(x[4]) for x in rows[1:]))
assert collections.Counter((x[1],x[2]) for x in rows[1:])==collections.Counter((r,n) for r,g in nets.items() for n in g)
write('Pins.csv',rows)

assert len(rows)==528 and all(x[3]=='INOUT' for x in rows[1:])
assert sum(bool(x[4]) for x in rows[1:])==510
assert sum(v['enforce'] for v in rules.values())==39
for line in """BAT_OK SWP.2 U6.1 R53.1 TP13.1
BQ_EN U2.5 U2.6 Q9.3 R66.2 TP20.1
CHG_EN2 U1.15 REN2.1 U7.2 TP14.1
EN_3V3 SWP.3 R7.1 U3.14 TP22.1
GPIO41_SP U1.34 REN1.1 TP21.1
USB_ALIVE U7.5 Q9.1 R69.1 TP19.1
UV_IN U6.3 R51.2 R52.1 R53.2 C51.1 Q8.3 TP11.1
UV_REF U6.4 U6.5 TP12.1""".splitlines():
 net,*expected=line.split()
 assert sorted(expected)==sorted(r+'.'+pin for _,r,pin,_,n in rows[1:] if n==net),net
print('8 power and control nets match expected endpoints')

