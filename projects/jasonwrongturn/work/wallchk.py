import json
F=json.load(open('data/frames.json'))
def inside(x,z,y): return -3.45<x<3.45 and -2.95<z<2.95 and y<3.0
bad={}
for i,r in enumerate(F):
    c=r['cam']; p=[c['pos'][0]-1080,c['pos'][1],c['pos'][2]]; l=[c['look'][0]-1080,c['look'][1],c['look'][2]]
    ci=inside(p[0],p[2],p[1]); li=inside(l[0],l[2],l[1])
    # count wall crossings along segment
    cr=0; prev=ci
    for k in range(1,41):
        t=k/40; q=[p[j]+(l[j]-p[j])*t for j in range(3)]; s=inside(q[0],q[2],q[1])
        if s!=prev:
            # allow door (x 0.6..1.6 at z 2.95, y<2) and hole after smash
            if not (abs(q[2]-2.95)<0.2 and (0.6<q[0]<1.6 or (i>=1862 and -1.0<q[0]<0.3)) and q[1]<2.0): cr+=1
        prev=s
    if cr or (r['sid'] in ('s32','s33','s34','s35','s36','s37','s38','s39','s40') and not ci): bad.setdefault(r['sid'],[]).append(i)
for s,v in bad.items(): print(s, v[0], v[-1], len(v))
