# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Metric pronation and supination witnesses about the registered radioulnar axis."""
from math import radians,sin,cos,dist,sqrt
from geometry import ROOT,ASSET,load,obj,write,claim,COPYRIGHT,LICENSE,LICENSE_URL
from author import RUN,base

# Distal ulnar foveal centre and proximal radial-head rotation centre.
DISTAL=(.0005,.0114,.0014)
PROXIMAL=(.0223,.2124,.0015)
axis=[b-a for a,b in zip(DISTAL,PROXIMAL)]
length=sqrt(sum(a*a for a in axis))
axis=[a/length for a in axis]

def rotate(point, angle):
    p=[a-b for a,b in zip(point,DISTAL)]
    x,y,z=axis
    c,s=cos(angle),sin(angle)
    v=x*p[0]+y*p[1]+z*p[2]
    cross=(y*p[2]-z*p[1],z*p[0]-x*p[2],x*p[1]-y*p[0])
    return tuple(DISTAL[i]+p[i]*c+cross[i]*s+axis[i]*v*(1-c) for i in range(3))

def run():
    d=RUN/"motion"
    d.mkdir(parents=True,exist_ok=True)
    bones=load()
    angles={"ulna-fixed":0,"radius-neutral":0,"radius-pronation-12deg":-12,"radius-supination-12deg":12}
    result={}
    for name, angle in angles.items():
        original, faces=bones[name.split("-",1)[0]]
        transformed=[rotate(p,radians(angle)) for p in original] if angle else original
        edge_error=max(abs(dist(original[a],original[b])-dist(transformed[a],transformed[b]))
                       for t in faces for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])))
        source=d/(name+".obj")
        obj(source,(transformed,faces))
        target=d/name
        if not target.exists():
            base.native(["convert-3d","--source",source,"--out",target,"--license","CC-BY-NC-ND-4.0",
              "--uri",ASSET+"#"+name,"--creator","Timothy Charles Holborn",
              "--attribution",f"{COPYRIGHT}, {LICENSE} {LICENSE_URL}"],d/(name+".log"))
        leaf=next(target.glob("*.10d"))
        result[name]=dict(angleDegrees=angle,vertices=len(original),triangles=len(faces),
                          maximumVertexDisplacementMm=1000*max(dist(a,b) for a,b in zip(original,transformed)),
                          maximumAnalyticEdgeLengthChangeMm=1000*edge_error,leaf=claim(leaf))
    write(d/"motion-receipt.json",axisDistalM=DISTAL,axisProximalM=PROXIMAL,axisUnitVector=axis,
          states=result,fixedUlna=True,scope="Discrete engineering axis witness. Does not establish full clinical range, dynamic membrane tension, or pronator recruitment.")

if __name__=="__main__":
    run()
