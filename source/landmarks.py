# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ROOT,load,claim,write
import json
from math import dist
from sources import ATLAS
r=ATLAS/"production-wave-16/evidence/forearm/left-radius/r3/qa/geometry-at-seal.json"
u=ATLAS/"production-wave-09/left-ulna/landmarks.json"
bones=load()
out={}
for bone,path in (("radius",r),("ulna",u)):
    out[bone]={}
    for name,record in json.loads(path.read_text(encoding="utf8"))["landmarks"].items():
        from geometry import smooth
        if bone=="radius":
            x,y,z=record["pointM"]
            point=(x+.0188+.0058*smooth((y-.088)/.022),y*.921+.10946,z+.0012)
        else:
            point=tuple(v*.01 for v in record["pointCm"])
        out[bone][name]=dict(transformed=point,
                           nearestNativeSurfaceVertexMm=1000*min(dist(point,vert) for vert in bones[bone][0]))
write(ROOT/"geometry-b/anatomic-registration.json",sources=[claim(r),claim(u)],landmarks=out,
      ulnarCoordinateTransform="source cm ×0.01",
      radialCoordinateTransform="x = x_source + 0.0188 + 0.0058*smoothstep(clamp((y_source - 0.088)/0.022)); y = 0.921*y_source + 0.10946; z = z_source + 0.0012",
      interpretation="Separate historic models realigned to an illustrative radioulnar pose. Landmark drift is engineering transform fit, not donor registration.")
