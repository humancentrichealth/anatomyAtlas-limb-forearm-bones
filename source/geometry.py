# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Registered shells adapted from Wave 59 Template A's retained forearm references."""
from collections import Counter
from math import cos, sin, tau
from pathlib import Path
import json
from sources import ROOT, FILES, EXPECTED, decode, sha256

COPYRIGHT="Copyright (c) 2026 Timothy Charles Holborn"
LICENSE="CC BY-NC-ND 4.0"
LICENSE_URL="https://creativecommons.org/licenses/by-nc-nd/4.0/"
N=48
ASSET="urn:qualia:anatomy:medical-atlas:limb:adult-reference:female-left-articulated-radius-ulna-olecranon-trochlear-notch-and-interosseous-space-skl2:r2"
MED=ASSET+"#radial-ulnar-diaphyseal-medullary-lumen"
WINDOW=ASSET+"#radioulnar-interosseous-membrane-aperture-lumen"
STEM=ASSET.split(":")[-2]

def claim(path):
    return {"path":str(path),"sha256":sha256(path.read_bytes()).hexdigest()}

def write(path, **data):
    path.write_text(json.dumps(dict(copyright=COPYRIGHT,license=LICENSE,licenseUrl=LICENSE_URL,**data),indent=2)+"\n",encoding="utf8")

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def load():
    bones={}
    for bone,path in FILES.items():
        assert claim(path)["sha256"]==EXPECTED[bone]
        coords,faces=decode(path)
        if bone=="ulna":
            coords=[tuple(v*.01 for v in p) for p in coords]
        else:
            # Whole-bone affine anatomical landmark registration, not shared specimen registration.
            coords=[(x+.0188+.0058*smooth((y-.088)/.022),y*.921+.10946,z+.0012) for x,y,z in coords]
        bones[bone]=(coords,faces)
    return bones

def slice_segments(surf,y):
    pts, faces = surf
    for face in faces:
        v=[pts[i] for i in face]
        if not min(p[1] for p in v)<y<max(p[1] for p in v):
            continue
        cross=[]
        for a,b in zip(v,v[1:]+v[:1]):
            if (a[1]<=y)<(b[1]<=y) or (b[1]<=y)<(a[1]<=y):
                f=(y-a[1])/(b[1]-a[1])
                cross.append((a[0]+f*(b[0]-a[0]),a[2]+f*(b[2]-a[2])))
        if len(cross)==2:
            yield cross

def ring_at(surf,y,ratio=1, count=N):
    seg=list(slice_segments(surf,y))
    if not seg:
        raise ValueError(y)
    ends=[p for pair in seg for p in pair]
    center=[sum(p[i] for p in ends)/len(ends) for i in range(2)]
    cx,cz=center
    points=[]
    for i in range(count):
        x,z=cos(tau*i/count),sin(tau*i/count)
        values=[]
        for (ax,az),(bx,bz) in seg:
            dx,dz=bx-ax,bz-az
            det=x*dz-z*dx
            if abs(det)<1e-14: continue
            r=((ax-cx)*dz-(az-cz)*dx)/det
            u=((ax-cx)*z-(az-cz)*x)/det
            if r>0 and -1e-8<=u<=1+1e-8: values.append(r)
        r=min(values)*ratio
        points.append((cx+r*x,y,cz+r*z))
    return points

def strip(rings, cap=True, inward=False):
    verts=[p for ring in rings for p in ring]
    width=len(rings[0])
    faces=[]
    for k in range(len(rings)-1):
        for i in range(width):
            a=k*width+i
            b=k*width+(i+1)%width
            faces.extend(((a,a+width,b),(b,a+width,b+width)))
    if cap:
        first=len(verts)
        for ring in (rings[0],rings[-1]):
            verts.append(tuple(sum(p[i] for p in ring)/width for i in range(3)))
        bottom=(len(rings)-1)*width
        for i in range(width):
            j=(i+1)%width
            faces.extend(((first,i,j),(first+1,bottom+j,bottom+i)))
    if inward: faces=[(a,c,b) for a,b,c in faces]
    return verts,faces

def join(*parts):
    p,f=[],[]
    for coords,faces in parts:
        k=len(p)
        p.extend(coords)
        f.extend(tuple(k+i for i in tri) for tri in faces)
    return p,f

def obj(path, geometry):
    p,f=geometry
    assert set(Counter(tuple(sorted((a,b))) for face in f for a,b in zip(face,face[1:]+face[:1])).values())=={2}
    with path.open("w",encoding="utf8",newline="\n") as out:
        out.write(f"# {COPYRIGHT}\n# {LICENSE} {LICENSE_URL}\n")
        out.writelines(f"v {x:.10f} {y:.10f} {z:.10f}\n" for x,y,z in p)
        out.writelines(f"f {a+1} {b+1} {c+1}\n" for a,b,c in f)

def axes_clearance(base):
    rows=[]
    for y in (.004,.008,.012,.016,.020,.030,.050,.080,.10,.125,.15,.17,.19,.198,.203,.209,.215,.217):
        u=ring_at(base["ulna"],y)
        r=ring_at(base["radius"],y)
        rows.append([y, min(p[0] for p in r)-max(p[0] for p in u)])
    return rows

def cortex_edge(surf, y,z, lateral):
    values=[]
    for (ax,az),(bx,bz) in slice_segments(surf,y):
        if (az<=z<bz) or (bz<=z<az):
            values.append(ax+(bx-ax)*(z-az)/(bz-az))
    return (max if lateral else min)(values)

def membrane(bones, kind):
    # Central sheet free margin and the independent more anterior proximal oblique cord.
    cfg={"central":(.030,.171,0.0,.0014),
         "cord":(.186,.196,.0020,.0013),
         "local":(.149,.171,0.0,.0014)}
    lo,hi,z0,thickness=cfg[kind]
    rings=[]
    for i in range(41):
        t=i/40
        y=lo+(hi-lo)*t
        if kind=="cord":
            th=thickness*(.57+.43*sin(tau*t/2))
        else:
            th=thickness
        ring=[]
        for z,left in ((z0-th/2,True),(z0+th/2,True),(z0+th/2,False),(z0-th/2,False)):
            bound=cortex_edge(bones["ulna" if left else "radius"],y,z,left)
            ring.append((bound+(1 if left else -1)*.00010,y,z))
        rings.append(ring)
    return strip(rings)

def geometry():
    source=ROOT/"geometry-a"
    source.mkdir(exist_ok=True)
    bones=load()
    print("Lateral separating gaps mm",[(round(y*1000),round(d*1000,2)) for y,d in axes_clearance(bones)])
    for name,surf in bones.items():
        obj(source/(name+"-outer.obj"),surf)
        medulla=strip([ring_at(surf,.03913+.1437*i/44,min(.73,.19+min(i,44-i)*.105))
                      for i in range(45)],inward=True)
        obj(source/(name+"-medullary-registered.obj"),join(surf,medulla))
        local_stations=[.08403+.038*i/40 for i in range(41)]
        local_outer=strip([ring_at(surf,y,.998) for y in local_stations])
        local_inner=strip([ring_at(surf,y,min(.73,.19+min(i,40-i)*.12))
                           for i,y in enumerate(local_stations[2:-2])],inward=True)
        obj(source/(name+"-midshaft-medullary.obj"),join(local_outer,local_inner))
        bones[name]=join(surf,medulla)
    old=load()
    central,cord=(membrane(old,kind) for kind in ("central","cord"))
    obj(source/"central-interosseous-membrane.obj",central)
    obj(source/"proximal-oblique-cord.obj",cord)
    obj(source/"articulated-osseous-pair.obj",join(*bones.values(),central,cord))
    upper_rails=[strip([ring_at(surf,.14907+.0518*i/48,1) for i in range(49)])
                 for surf in old.values()]
    obj(source/"proximal-native-aperture.obj",join(*upper_rails,membrane(old,"local"),cord))
    write(source/"registration.json", boneSources=[claim(path) for path in FILES.values()],
          radialTransform={"scale":[1,.921,1],"translation":[.0188,.10946,.0012]},
          ulnarTransform={"scale":[.01,.01,.01],"translation":[0,0,0]},
          worldAxis={"+X":"left/lateral","+Y":"proximal","+Z":"anterior"},
          sourceSeparation=axes_clearance(load()))

if __name__=="__main__":
    geometry()


