# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from collections import defaultdict, deque, Counter
from functools import lru_cache
from itertools import product
from math import floor
from pathlib import Path
from struct import unpack_from
import json
from geometry import ROOT, ASSET, STEM, claim, write, ring_at, load
from sources import decode
from author import RUN, KEYS, PLANES, MED, WINDOW

def signed_grid(path):
    raw=path.read_bytes()
    version,encoding,count=unpack_from("<HBxI",raw,4)
    assert raw[:4]==b"SDFB" and version in (2,3) and encoding==1
    origin=unpack_from("<3f",raw,12)
    coarse=unpack_from("<3f",raw,24)
    scale=unpack_from("<f",raw,36)[0]
    coarse_size=tuple(n*8 for n in unpack_from("<3I",raw,40))
    records=defaultdict(dict)
    stride=(len(raw)-64)//count
    for i in range(count):
        index=64+i*stride
        x,y,z,level=unpack_from("<IIIB",raw,index)
        records[level].update({(x*8+j%8,y*8+j//8%8,z*8+j//64):v*scale
              for j,v in enumerate(unpack_from("<512h",raw,index+64))})
    top=max(records)
    spacing=tuple(v/2**top for v in coarse)
    dimensions=tuple((n-1)*2**top+1 for n in coarse_size)
    @lru_cache(maxsize=300000)
    def value(cell,level=top):
        exact=records[level].get(cell)
        if exact is not None:
            return exact
        if level==0: return 32767*scale
        weights=[((p//2,1),) if p%2==0 else ((p//2,.5),(p//2+1,.5)) for p in cell]
        return sum(wx*wy*wz*value((x,y,z),level-1) for (x,wx),(y,wy),(z,wz) in product(*weights))
    return origin,spacing,dimensions,top,value

def trilinear(info,p):
    origin,spacing,dim,level,value=info
    coords=[(x-o)/h for x,o,h in zip(p,origin,spacing)]
    lo=[floor(a) for a in coords]
    frac=[a-b for a,b in zip(coords,lo)]
    return sum(value(tuple(a+b for a,b in zip(lo,mask)))*
               product_weight(frac,mask) for mask in product((0,1),repeat=3))

def product_weight(frac,mask):
    w=1
    for y,m in zip(frac,mask):
        w*=y if m else (1-y)
    return w

NEIGHBORS=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def connected(info, p):
    origin,spacing,dim,level,value=info
    start=tuple(round((x-o)/h) for x,o,h in zip(p,origin,spacing))
    if value(start)<=0:
        return dict(seed=list(start),seedSignM=value(start),nodeCount=0,border=False)
    q=deque([start])
    visited={start}
    while q:
        c=q.popleft()
        if any(i==0 or i==n-1 for i,n in zip(c,dim)):
            return dict(seed=list(start),seedSignM=value(start),nodeCount=len(visited),border=True)
        for step in NEIGHBORS:
            a=tuple(x+y for x,y in zip(c,step))
            if a not in visited and value(a)>0:
                visited.add(a)
                q.append(a)
    return dict(seed=list(start),seedSignM=value(start),nodeCount=len(visited),border=False)

def readfield(owner):
    stem=STEM if owner=="whole" else KEYS[owner]
    p=RUN/"fields"/owner/"export"/(stem+".sdfb")
    return p,signed_grid(p)

def center(part,y):
    points=ring_at(part,y,.0001)
    return tuple(sum(v)/len(v) for v in zip(*points))

def shell_topology(path):
    pts,faces=decode(path)
    ed=Counter()
    ud=Counter()
    for a,b,c in faces:
        for x,y in ((a,b),(b,c),(c,a)):
            ed[x,y]+=1
            ud[min(x,y),max(x,y)]+=1
    return dict(vertices=len(pts),triangles=len(faces),boundaryEdges=sum(v==1 for v in ud.values()),
                nonmanifoldEdges=sum(v>2 for v in ud.values()),unbalanced=sum(v!=ed[y,x] for (x,y),v in ed.items()))

def main():
    whole=next((RUN/"repaired/source-whole").glob("*.10d"))
    scope=load()
    medullary={}
    for bone in scope:
        p,grid=readfield("medullary-"+bone)
        seed=center(scope[bone],.103)
        measured=connected(grid,seed)
        assert measured["nodeCount"]>80 and not measured["border"], measured
        medullary[bone]=dict(field=claim(p),pointM=seed,signAtCenterM=trilinear(grid,seed),**measured)
    p=RUN/"repaired/field-open/export/proximal-interosseous-open-interval.sdfb"
    grid=signed_grid(p)
    source=p.with_suffix(".10d")
    # Enumerate continuous straight, loading-free routes inside the bracket. The endpoint
    # coordinates are beyond both membranous surfaces, not the medullary compartments.
    routes=[[(k*.0005,j*.0005,-.006+i*.0004) for i in range(33)]
            for j in range(347,367) for k in range(7,40)]
    aperture_path=max(routes,key=lambda r:min(trilinear(grid,xyz) for xyz in r))
    values=[trilinear(grid,xyz) for xyz in aperture_path]
    assert min(values)>0,values
    path=[{"pointM":xyz,"signedDistanceM":v} for xyz,v in zip(aperture_path,values)]
    membrane=RUN/"repaired/field-membrane/export/central-interosseous-membrane.sdfb"
    mg=signed_grid(membrane)
    occupied=(.012,.103,0)
    signed=trilinear(mg,occupied)
    assert signed<0,signed
    write(RUN/"signed-geometric-qualification.json",whole=claim(whole),wholeMesh=shell_topology(whole),
          radialAndUlnarMedullae=medullary,interval=dict(field=claim(p),source=claim(source),
          exteriorConnectivity=connected(grid,aperture_path[len(aperture_path)//2]),axisDepthRoute=path,
          minimumRouteClearanceM=min(values),interpretation="Outside the central membrane and oblique cord. Positive across both anterior and posterior ends; the physical target is an open vascular passage."),
          midshaftMembrane=dict(field=claim(membrane),pointM=occupied,signedDistanceM=signed))

if __name__=="__main__":
    main()



