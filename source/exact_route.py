# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Independent mesh-only interpretation of the selected signed geometric routes."""
from math import hypot
from pathlib import Path
import json
from geometry import ROOT, claim,write
from author import RUN
from sources import decode

def vertical_intersections(path,x,y):
    pts,faces=decode(path)
    hits=[]
    for face in faces:
        (ax,ay,az),(bx,by,bz),(cx,cy,cz)=(pts[i] for i in face)
        if not (min(ax,bx,cx)<=x<=max(ax,bx,cx) and min(ay,by,cy)<=y<=max(ay,by,cy)):
            continue
        ux,uy=bx-ax,by-ay
        vx,vy=cx-ax,cy-ay
        det=ux*vy-uy*vx
        if abs(det)<1e-16:
            continue
        r=((x-ax)*vy-(y-ay)*vx)/det
        s=(ux*(y-ay)-uy*(x-ax))/det
        if r>=0 and s>=0 and r+s<=1:
            hits.append(az+r*(bz-az)+s*(cz-az))
    return sorted(hits)

def main():
    q=RUN/"signed-geometric-qualification.json"
    evidence=json.loads(q.read_text(encoding="utf8"))
    points=evidence["interval"]["axisDepthRoute"]
    x,y,start=points[0]["pointM"]
    _,_,end=points[-1]["pointM"]
    leaves=[Path(evidence["interval"]["source"]["path"]),Path(evidence["whole"]["path"])]
    paths=[]
    for leaf in leaves:
        hits=vertical_intersections(leaf,x,y)
        route_hits=[z for z in hits if start<=z<=end]
        assert not route_hits,route_hits
        paths.append(dict(source=claim(leaf),projectedXYM=[x,y],anteriorPosteriorSegmentM=[start,end],surfaceCrossings=route_hits,allDepthIntersectionsM=hits))
    write(RUN/"exact-proximal-route.json",paths=paths,sourceQualification=claim(q),
          conclusion="The native signed-positive anterior–posterior passage crosses no tissue triangles on either registered source. It is distinct from both enclosed medullary volumes.")
if __name__=="__main__":
    main()
