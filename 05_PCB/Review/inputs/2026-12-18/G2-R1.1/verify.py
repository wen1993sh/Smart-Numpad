"""Rebuild the G2-R1.1 derived BOM with --write. Default is read-only."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
r1 = here.parent / 'G2-R1'
base = here.parent / 'V1.8'
target = here / 'BOM.csv'
special = '用户确认停产余料，标准型SMT，下单复核'
four = {'J1','ENC1','MIC1','U3'}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def read(folder):
    with (folder/'BOM.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    result = {row['位号']: row for row in rows}
    require(len(result) == len(rows) == 189, 'BOM count or duplicate')
    return result

def build():
    manifest = (r1/'SHA256.txt').read_text('utf8').splitlines()
    require(len(manifest) == 29, 'R1 manifest')
    for line in manifest:
        digest, name = line.split('  ',1)
        require(hashlib.sha256((r1/name).read_bytes()).hexdigest() == digest, name)
    old, current = read(base), read(r1)
    require(old.keys() == current.keys(), 'references')
    require({k for k in old if old[k] != current[k]} == four, 'unexpected changes')
    require(old['MIC1']['状态'] == special, 'MIC1 baseline')
    comps = json.loads((r1/'Numpad-V1.enet').read_text('utf-8-sig'))['components']
    props = {v['props']['Designator']: v['props'] for v in comps.values()}
    require(props.keys() == old.keys(), 'enet')
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=[*current['MIC1'],'封装状态'], lineterminator='\n')
    writer.writeheader()
    for ref, row in current.items():
        for key in row.keys() - {'状态','库封装名称','封装UUID','来源'}:
            require(row[key] == old[ref][key], ref+' '+key)
        if ref in four:
            require(row['状态']=='候选，装配待核',ref)
            require(row['封装UUID']==props[ref]['Footprint'] and
                    row['库封装名称']==props[ref]['FootprintName'],ref+' binding')
        writer.writerow({**row, '状态':old[ref]['状态'],
                         '封装状态':row['状态'] if ref in four else ''})
    return out.getvalue().encode('utf-8-sig')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    expected = build()
    if args.write:
        target.write_bytes(expected)
    require(target.read_bytes()==expected, 'derived BOM mismatch')
    rows = read(here)
    require({k for k,v in rows.items() if v['封装状态']=='候选，装配待核'}==four,'assembly')
    require(Counter(v['状态'] for v in rows.values())==
            Counter({'候选待核':114,'待审':52,'非采购':22,special:1}), 'status counts')
    mic = rows['MIC1']
    require([mic[k] for k in ('候选订货号','商城参考编号','状态')]==['ICS-43434','C5656610',special], 'MIC1')
    print('R1 hashes 29/29, references 189/189, four footprint bindings match R1 enet.')
    print('Status matches V1.8 for every row. MIC1 EOL and standard SMT conditions preserved.')
    print('BOM.csv SHA256',hashlib.sha256(expected).hexdigest())
