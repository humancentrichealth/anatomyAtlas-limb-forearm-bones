# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ASSET,STEM,MED,claim,write,ROOT
from author import RUN,base,NOTICE,invoke,acquire_mesh,joint_code,JOINTS
from repair import NEW,native
import sys
import json

DENSITY={1:(1050,.22),2:(1050,.22)}

def encode_joint():
    authorities=[]
    for i,(iri,parent,limit,length) in enumerate(JOINTS):
        props=dict(iri=iri,swing_twist_rad=[0,0,-limit,limit],
                   bone_length_m=length,epistemic_tier=6,observation_method=0,confidence_q8=170)
        if parent is not None:
            props["parent"]=parent
        if i in DENSITY:
            props["cortical_bmd_mg_cm3"],props["trabecular_bv_tv"]=DENSITY[i]
        authorities.append("{"+",".join(f"{k}:{json.dumps(v)}" for k,v in props.items())+"}")
    return "["+",".join(authorities)+"]"

def package():
    original=native("whole")
    fast="retained" in sys.argv
    if fast: original=next((NEW/"source-whole-canonical-iri").glob("*.10d"))
    folder=NEW/("field-osteological-retained" if fast else "field-osteological")
    identity='base_10d:"mesh",' if fast else f'entity_iri:"{ASSET}",'
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    ring=[[-.001,0,-.001],[.001,0,-.001],[.001,0,.001],[-.001,0,.001]]
    rows.append(base.loft("anchor_mesh",[ring,[[x,.003,z] for x,_,z in ring]],caps=True,samples=2))
    rows.append(acquire_mesh(rows,"whole"))
    rows.append(invoke("sealed","manifold.seal_sdf_brick_10d",f'''{{mesh:registered.mesh,
        {identity}wall_iri:"{ASSET}#forearm-tissue",lumen_iri:"{MED}",
        resolution:56,padding:0.003,narrow_band_voxels:4.0}}'''))
    rows.append(invoke("rig","kinetics.compile_skl2_rig",f'{{source:sealed.asset,joints:{encode_joint()}}}'))
    outputs={STEM+".10d":"rig.container_10d",STEM+".sdfb":"sealed.field"}
    base.execute_vibe(folder,base.source(rows,outputs),"field.hmc",[("mesh","10d",original)])

def rebind():
    # Outputs the exact SDFB copied from the finished primary installed under the
    # same leaf, with literal parameter IDs linked to matching SKL2 joint records.
    from struct import unpack_from
    from primary_select import primary_folder
    source=primary_folder()/"export"/(STEM+".10d")
    folder=NEW/"osteological-rebind"
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    rows.append(invoke("rig","kinetics.compile_skl2_rig",f'{{source:"primary",joints:{encode_joint()}}}'))
    base.execute_vibe(folder,base.source(rows,{STEM+".10d":"rig.container_10d"}),"rig.hmc",[("primary","10d",source)])

if __name__=="__main__":
    import sys
    (rebind if sys.argv[1:]==["rebind"] else package)()

