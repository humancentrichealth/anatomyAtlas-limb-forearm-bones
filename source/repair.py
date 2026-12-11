# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ROOT,load,strip,membrane,cortex_edge,join,obj,write,claim
from author import RUN,ASSET,STEM,WINDOW,MED,EXTERIOR,WALL,NOTICE,invoke,base,acquire_mesh,joint_code,JOINTS
from sources import decode

NEW=RUN/"repaired"
GEOM=ROOT/"geometry-b"

def geometry():
    GEOM.mkdir(exist_ok=True)
    old=load()
    sections=[]
    for i in range(181):
        y=.030+.141*i/180
        ring=[]
        for z,left in ((-.0007,True),(.0007,True),(.0007,False),(-.0007,False)):
            boundary=cortex_edge(old["ulna" if left else "radius"],y,z,left)
            ring.append((boundary+(1 if left else -1)*.00065,y,z))
        sections.append(list(reversed(ring)))
    central=strip(sections)
    cord=membrane(old,"cord")
    # Read both cortical shells and modeled inner walls in the exact accepted frame.
    import json
    partial=[]
    path_src=RUN/"motion"
    from geometry import ring_at
    for surf in old.values():
        medulla=strip([ring_at(surf,.03913+.1437*i/44,min(.73,.19+min(i,44-i)*.105)) for i in range(45)],inward=True)
        partial.append(join(surf,medulla))
    obj(GEOM/"repaired-articulated-forearm.obj",join(*partial,central,cord))
    obj(GEOM/"repaired-midshaft-membrane.obj",central)
    rails=[strip([ring_at(surf,.14907+.0518*i/48,1) for i in range(49)]) for surf in old.values()]
    cropped=strip([row for row in sections if row[0][1]>.1495])
    obj(GEOM/"repaired-proximal-open-interval.obj",join(*rails,cropped,cord))
    write(GEOM/"registered-attachment-clearance.json",nativeCentroidFrames="unmodified metric frame",
          membraneSamplingStations=181,nominalLateralRailClearanceM=.00065,
          interpretation="Explicit osseous compartment registration with a small conformal display separation at the entheseal rails. The separation is a discretization allowance and is not an additional anatomical path.")

def native(which):
    NEW.mkdir(exist_ok=True)
    geometry_name={"whole":"repaired-articulated-forearm","membrane":"repaired-midshaft-membrane",
                   "open":"repaired-proximal-open-interval"}[which]
    original=GEOM/(geometry_name+".obj")
    target=NEW/("source-"+which)
    if not target.exists():
        base.native(["convert-3d","--source",original,"--out",target,"--license","CC-BY-NC-ND-4.0",
                     "--uri",ASSET+"#"+which+"-geometry","--creator","Timothy Charles Holborn",
                     "--attribution","Copyright (c) 2026 Timothy Charles Holborn, CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/"],NEW/(which+"-conversion.log"))
    leaf=next(target.glob("*.10d"))
    return leaf

def sealed(which):
    leaf=native(which)
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    ring=[[-.001,0,-.001],[.001,0,-.001],[.001,0,.001],[-.001,0,.001]]
    rows.append(base.loft("anchor_mesh",[ring,[[x,.003,z] for x,_,z in ring]],caps=True,samples=2))
    rows.append(acquire_mesh(rows,which))
    iri=ASSET if which=="whole" else ASSET+"#"+which+"-same-frame-source"
    wall=ASSET+"#interosseous-membrane-tissue" if which=="membrane" else WALL
    rows.append(invoke("sealed","manifold.seal_sdf_brick_10d",f'''{{mesh:registered.mesh,
        entity_iri:"{iri}",wall_iri:"{wall}",lumen_iri:"{EXTERIOR}",resolution:{56 if which=="whole" else 48},padding:0.003,narrow_band_voxels:4.0}}'''))
    name={"whole":STEM,"membrane":"central-interosseous-membrane","open":"proximal-interosseous-open-interval"}[which]
    resources={name+".10d":"sealed.asset",name+".sdfb":"sealed.field"}
    if which=="whole":
        rows.append(invoke("rigged","kinetics.compile_skl2_rig",f'{{source:sealed.asset,joints:{joint_code(JOINTS)}}}'))
        resources[name+".10d"]="rigged.container_10d"
    else:
        section,plane=("axial-midshaft-membrane-tissue-control","[0,1,0,-0.103]") if which=="membrane" else ("coronal-proximal-interosseous-open-interval","[0,0,1,0]")
        rows.append(invoke("cut","manifold.configure_interactive_cutaway",f'{{source:sealed.asset,plane_abcd:{plane}}}'))
        resources["sections/"+section+".json"]="cut.descriptor"
    base.execute_vibe(NEW/("field-"+which),base.source(rows,resources),"field.hmc",[("mesh","10d",leaf)])

if __name__=="__main__":
    import sys
    if sys.argv[1]=="geometry": geometry()
    elif sys.argv[1]=="convert": native(sys.argv[2])
    else: sealed(sys.argv[2])

