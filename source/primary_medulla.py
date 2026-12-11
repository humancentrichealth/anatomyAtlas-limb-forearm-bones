# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Exact primary mesh cap areas, closed components, and native medullary pick identity."""
from collections import defaultdict
from pathlib import Path
from geometry import load,write,claim,MED
from author import RUN,STEM
from primary_select import primary_folder
from sources import decode
from qualify import signed_grid,trilinear,connected,center
import json

def loops(surface,y):
    pts,faces=surface
    points={}
    adjacency=defaultdict(set)
    for face in faces:
        tri=[pts[i] for i in face]
        crossings=[]
        for a,b in zip(tri,tri[1:]+tri[:1]):
            if (a[1]<=y)==(b[1]<=y):
                continue
            f=(y-a[1])/(b[1]-a[1])
            crossing=(a[0]+f*(b[0]-a[0]),a[2]+f*(b[2]-a[2]))
            key=tuple(round(x*1e8) for x in crossing)
            crossings.append(key)
            points[key]=crossing
        if len(set(crossings))==2:
            a,b=crossings
            adjacency[a].add(b)
            adjacency[b].add(a)
    assert all(len(e)==2 for e in adjacency.values())
    todo=set(adjacency)
    output=[]
    while todo:
        first=next(iter(todo))
        loop=[first]
        previous=first
        current=next(iter(adjacency[first]))
        while current!=first:
            loop.append(current)
            next_step=next(iter(adjacency[current]-{previous}))
            previous,current=current,next_step
        todo.difference_update(loop)
        output.append([points[k] for k in loop])
    return output

def inside(position,loop):
    x,z=position
    return sum((a[1]<=z<b[1] or b[1]<=z<a[1]) and
               (x<a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]))
               for a,b in zip(loop,loop[1:]+loop[:1]))%2==1

def area(loop):
    return abs(sum(x1*z2-x2*z1 for (x1,z1),(x2,z2) in zip(loop,loop[1:]+loop[:1])))*.5

def main():
    p=primary_folder()/"export"
    src=p/(STEM+".10d")
    field=p/(STEM+".sdfb")
    selected=json.loads((RUN/"clean-primary-plane.json").read_text())
    y=-selected["plane"][3]
    exact=loops(decode(src),y)
    positives=[poly for poly in exact if sum(inside(poly[0],other) for other in exact if poly is not other)%2]
    assert len(positives)==2,[(area(poly),len(poly)) for poly in exact]
    expected=load()
    grid=signed_grid(field)
    enclosed={}
    for bone,surf in expected.items():
        point=center(surf,y)
        matched=[poly for poly in positives if inside((point[0],point[2]),poly)]
        assert len(matched)==1
        field_component=connected(grid,point)
        assert not field_component["border"] and field_component["nodeCount"]>40,field_component
        enclosed[bone]={"seedMm":[1000*u for u in point],"exactMedullaryAreaMm2":area(matched[0])*1e6,
                        "nativeSignedDistanceMm":1000*trilinear(grid,point),"nativePositiveComponent":field_component}
    d=RUN/"primary-medullary-selected-controls/export/sections"/(selected["descriptor"]+".json")
    desc=json.loads(d.read_text(encoding="utf8"))
    assert desc["source_sha256"]==claim(src)["sha256"]
    groups=[g for g in desc["pick_groups"] if g["surface_region"]==2]
    assert sum(g["index_count"]//3 for g in groups if g["iri"]==MED)>=350
    assert all(g["iri"]==MED for g in groups)
    write(RUN/"primary-medullary-qualification.json", source=claim(src),field=claim(field),descriptor=claim(d),
          referenceExactAxialPlane=[0,1,0,-.103],selectedPrimaryCompanionPlane=desc["plane_abcd"],nativeWallTriangles=desc["cut_wall_triangles"],
          nativeAggregateMedullaryTriangles=desc["lumen_triangles"],genuineClosedExactContourCount=2,
          medullary=enclosed,compartmentOccupancy="osteological-medullary-canal-in-vivo-marrow-occupied")
if __name__=="__main__":
    main()




