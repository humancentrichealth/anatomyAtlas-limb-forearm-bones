# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Reassign the observed positive raster bridge to technical exterior."""
from author import RUN,ASSET,STEM,WALL,EXTERIOR,KEYS,NOTICE,base,invoke,convert,acquire_mesh
import json

def run():
    original=convert("aperture")
    directory=RUN/"open-aperture-control"
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    ring=[[-.001,0,-.001],[.001,0,-.001],[.001,0,.001],[-.001,0,.001]]
    rows.append(base.loft("anchor_mesh",[ring,[[x,.003,z] for x,_,z in ring]],caps=True,samples=2))
    rows.append(acquire_mesh(rows,"aperture"))
    rows.append(invoke("sealed","manifold.seal_sdf_brick_10d",f'''{{mesh:registered.mesh,
      entity_iri:"{ASSET}#proximal-interosseous-open-interval-source",wall_iri:"{WALL}",lumen_iri:"{EXTERIOR}",
      resolution:48,padding:0.003,narrow_band_voxels:4.0}}'''))
    out={"proximal-interosseous-open-interval.10d":"sealed.asset","proximal-interosseous-open-interval.sdfb":"sealed.field"}
    for i,(name,plane) in enumerate((("oblique-proximal-interosseous-open-interval-control",[0,-.1,1,.0171]),
                         ("coronal-proximal-interosseous-open-interval",[0,0,1,0]))):
        cut="section_"+str(i)
        rows.append(invoke(cut,"manifold.configure_interactive_cutaway",f'{{source:sealed.asset,plane_abcd:{json.dumps(plane)}}}'))
        out[f"sections/{name}.json"]=cut+".descriptor"
    base.execute_vibe(directory,base.source(rows,out),"open-interval.hmc",[("mesh","10d",original)])

if __name__=="__main__":
    run()
