import json,csv,collections,sys
from pathlib import Path
roles={'U1':'G P I O O I D O O D D D B B O B D O O O I I I O D B I B B B I I I B O I O I I G G',
'U2':'A P P I I I D G D P P A P A A A G','U3':'I D P G I D P P B G B P P I I','U4':'I I P G B P','U5':'I I G O P','MIC1':'I I G I P O','U6':'O G I I O P','U7':'I I I G O A A P','Q2':'I A A'}
names=dict(G='Ground',P='Power',I='IN',O='OUT',D='Open Collector',B='BI',A='Passive')
def role(r,n):
 seq=roles.get(r,'G I P O' if r.startswith('LED') else 'I A D' if r.startswith('Q') else None)
 return names[seq.split()[int(n)-1]] if seq else 'Passive'
def model(root,write=False):
 rows=[]
 for f in sorted(root.rglob('*.esch2')):
  parts={};refs=collections.defaultdict(list);nums={};lines=f.read_bytes().decode().split('\n');types=[]
  for i,l in enumerate(lines):
   if not l.strip() or l.endswith('||'):continue
   h,t=map(json.loads,l.rstrip('|').split('||'))
   if h['type']=='COMPONENT':parts[h['id']]=t['partId']
   k=t.get('key')
   if k=='Designator' and t['parentId'] in parts:refs[parts[t['parentId']]].append(t['value'])
   if k=='Pin Number':nums[t['partId'],t['parentId']]=t['value']
   if k=='Pin Type':types.append((i,t))
  for i,t in types:
   part=t['partId'];n=nums[part,t['parentId']]
   if not refs[part]:continue
   kinds={role(r,n) for r in refs[part]}
   assert len(kinds)==1
   typ=kinds.pop()
   if write:
    assert t['value']=='INOUT'
    lines[i]=lines[i].replace('"value":"INOUT"','"value":"'+typ+'"')
   else:assert t['value']==typ,(f,n,t['value'],typ)
   for r in refs[part]:rows.append((r,n,typ))
  if write:f.write_bytes(('\n'.join(lines)).encode())
 rows=sorted(set(rows))
 assert len(rows)==len(set((r,n) for r,n,_ in rows))==527
 return rows
