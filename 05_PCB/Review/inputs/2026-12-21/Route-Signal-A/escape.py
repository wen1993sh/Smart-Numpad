"""Local free-space estimate. Does not test simultaneous paths, angles or return copper."""
from check import obs,prior,missing,ps,q
from shapely import box,union_all,get_parts
import csv

window=box(10,3,49,40)
def escape(net,relax):
    blocks=[[],[]]
    vias=[]
    for key,n,l,h,tag in obs:
        if not h.intersects(window):continue
        if relax and tag in ('t','v') and n in prior and n!='GND':continue
        if n==net:continue
        gap=.30 if tag=='s' else 0 if tag=='z' else .1524
        for i in ([l-1] if l else [0,1]):
            blocks[i].append(h.buffer(.08+gap,quad_segs=12))
        vias.append(h.buffer(.30+gap,quad_segs=12))
    parts=[list(get_parts(window.difference(union_all(b)))) for b in blocks]
    free=window.difference(union_all(vias))
    # Each connected via region is contained in one component on each side.
    links={}
    for island in get_parts(free):
        point=island.representative_point()
        pair=[next(( (l+1,i) for i,g in enumerate(side) if g.covers(point)),None) for l,side in enumerate(parts)]
        if None not in pair:
            a,b=pair
            links.setdefault(a,set()).add(b)
            links.setdefault(b,set()).add(a)
    return {k:reachable(k,parts,links) for k,(n,l,p) in ps.items() if n==net and p.intersects(window)}

def reachable(k,parts,links):
    _,l,pad=ps[k]
    l=int(l)
    reached={(l,i) for i,g in enumerate(parts[l-1]) if g.intersects(pad)}
    todo=list(reached)
    while todo:
        a=todo.pop()
        for b in links.get(a,set())-reached:
            reached.add(b)
            todo.append(b)
    return any(parts[l-1][i].intersects(window.boundary) for l,i in reached)

with (q/'Escape.csv').open('w',newline='',encoding='utf8') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['net','pad','to_window_edge','without_new_signal_routes'])
    for n in sorted(missing-{'GND'}):
        current,relaxed=escape(n,False),escape(n,True)
        for k in sorted(current):w.writerow([n,k,current[k],relaxed[k]])
