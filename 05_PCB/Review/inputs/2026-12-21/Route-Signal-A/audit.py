"""Compare copper with the reviewed R2 commit and export the current net ledger."""
from check import q,pcb,tr,via,allnets,groups,obs,prior,missing,drc,count_open
import subprocess,csv,json,math
from collections import Counter

def copper(raw):
    rows=raw.decode('utf8').splitlines()
    result=Counter()
    for row in rows[max(i for i,r in enumerate(rows) if '"docType":"PCB"' in r):]:
        hdr,body=row.split('||',1)
        kind=json.loads(hdr)['type']
        if kind in ('LINE','VIA'):
            v=json.loads(body.rstrip('|') or '{}')
            if v:result[v['netName'],kind,json.dumps(v,sort_keys=True)]+=1
    return result

baseline='21d5a50f4c5c89b2e9b8050002be792843b6479f'
old=copper(subprocess.check_output(['git','show',baseline+':05_PCB/Numpad-V1/pcb/PCB1.epcb2'],cwd=q))
new=copper(pcb.read_bytes())
def counts(diff):
    return Counter((n,z) for n,z,_ in diff.elements())
minus,plus=counts(old-new),counts(new-old)
print('R2 removed',minus)
print('R2 closed nets with changes',sorted({n for n,z in plus|minus}-prior.keys()))
print('Newly closed',sorted(prior.keys()-missing))
opens=count_open(drc)
with (q/'Nets.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['net','R2_open_entries','open_entries','connected_groups','length_mm','vias','removed_lines','added_lines','removed_vias','added_vias','open_pad_groups'])
    for net in sorted(allnets):
        length=sum(math.dist(a[3:5],a[5:]) for a in tr if a[0]==net)
        pieces=groups(net)
        pads=' | '.join(' '.join(sorted(obs[i][0] for i in part if obs[i][4]=='p')) for part in pieces) if net in missing else ''
        w.writerow([net,prior.get(net,0),opens.get(net,0),len(pieces),round(length,3),sum(a[0]==net for a in via),minus[net,'LINE'],plus[net,'LINE'],minus[net,'VIA'],plus[net,'VIA'],pads])
