# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Wave 59 Template A native stages with Wave 70/71 split fields and final strict reopen."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import importlib.util
import json
import sys
from geometry import ROOT, ASSET, STEM, MED, WINDOW, claim, COPYRIGHT, LICENSE, LICENSE_URL

def load_module(name,filename):
    spec=importlib.util.spec_from_file_location(name,filename)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

production=ROOT.parent.parent
gold=production/"anatomy-wave59/limb-wrist-carpal-r2/author.py"
reference=production/"anatomy-wave71/rt-personal-sanctuary-dyad-r2/author.py"
base=load_module("wave68_pipeline",production/"anatomy-wave68/rt-actions-vibescript-r2/author.py")
base.HERE=ROOT
NOTICE=f'// {COPYRIGHT}\n// {LICENSE} {LICENSE_URL}'
RUN=ROOT/"native-a"
SOURCE=ROOT/"geometry-a"
WALL=ASSET+"#forearm-tissue"
EXTERIOR=ASSET+"#unassigned-exterior"
KEYS={
    "whole":"articulated-osseous-pair",
    "medullary-radius":"radius-midshaft-medullary",
    "medullary-ulna":"ulna-midshaft-medullary",
    "aperture":"proximal-native-aperture",
    "motion-radius":"radius-medullary-registered",
    "motion-ulna":"ulna-medullary-registered",
    "membrane":"central-interosseous-membrane",
}
PLANES={
    "coronal-articulated-radius-ulna":("whole",[0,0,1,0]),
    "sagittal-olecranon-trochlear-notch":("whole",[1,0,0,0]),
    "axial-midshaft-radioulnar-interosseous":("whole",[0,1,0,-.103]),
    "axial-midshaft-radius-isolated-medullary":("medullary-radius",[0,1,0,-.103]),
    "axial-midshaft-ulna-isolated-medullary":("medullary-ulna",[0,1,0,-.103]),
    "oblique-proximal-interosseous-oblique-cord-aperture":("aperture",[0,-.10,1,.0171]),
}
JOINTS=[
    (ASSET,None,0,.249),
    (ASSET+"#left-ulna",0,0,.249),
    (ASSET+"#left-radius-pronation-supination",1,.7,.221),
    (ASSET+"#proximal-radioulnar-articulation",2,.7,.014),
    (ASSET+"#distal-radioulnar-articulation",2,.7,.014),
    (MED,2,0,.144),
    (WINDOW,0,0,.013),
    (ASSET+"#interosseous-membrane",0,0,.14),
]

def joint_code(rows):
    return json.dumps([dict(iri=iri,**({"parent":parent} if parent is not None else {}),
                     swing_twist_rad=[0,0,-limit,limit],bone_length_m=length,
                     epistemic_tier=6,observation_method=0,confidence_q8=170)
                     for iri,parent,limit,length in rows]).replace('"iri":','iri:').replace('"parent":','parent:').replace('"swing_twist_rad":','swing_twist_rad:').replace('"bone_length_m":','bone_length_m:').replace('"epistemic_tier":','epistemic_tier:').replace('"observation_method":','observation_method:').replace('"confidence_q8":','confidence_q8:')

def invoke(name,op,args):
    return base.invoke(name,op,args)

def convert(kind):
    label=KEYS[kind]
    scope=RUN/"source"/kind
    scope.parent.mkdir(parents=True,exist_ok=True)
    if not scope.exists():
        base.native(["convert-3d","--source",SOURCE/(label+".obj"),"--out",scope,"--license","CC-BY-NC-ND-4.0",
                      "--uri",ASSET+"#"+kind+"-geometry","--creator","Timothy Charles Holborn",
                      "--attribution",f"{COPYRIGHT}, {LICENSE} {LICENSE_URL}"],scope.parent/(kind+"-conversion.log"))
    actual=list(scope.glob("*.10d"))
    assert len(actual)==1,(kind,actual)
    return actual[0]

def acquire_mesh(rows,kind, key="mesh",var="registered",rig=None):
    reader=ASSET+"#"+kind+"-geometry"
    if rig is None:
        rows.append(invoke("anchor","manifold.compile_10d",f'{{mesh:anchor_mesh,entity_iri:"{ASSET}#reader"}}'))
        rows.append(invoke("reader","kinetics.compile_skl2_rig",f'{{source:anchor,joints:{joint_code([(reader,None,0,.018)])}}}'))
        rig="reader.rig"
    return invoke(var,"kinetics.bind_skin_and_morphs",f'{{source:"{key}",rig:{rig},binds:[{{iri:"{reader}",world_position_m:[0,0,0],world_rotor_wxyz:[1,0,0,0]}}],actor_group_iri:"{reader}",context_iri:"{ASSET}",method:"envelope",falloff_m:0.1}}')

def fields(kind):
    mesh=convert(kind)
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    ring=[[-.001,0,-.001],[.001,0,-.001],[.001,0,.001],[-.001,0,.001]]
    rows.append(base.loft("anchor_mesh",[ring,[[x,.003,z] for x,_,z in ring]],caps=True,samples=2))
    rows.append(acquire_mesh(rows,kind))
    lumen=WINDOW if kind=="aperture" else MED if kind.startswith("medullary") else EXTERIOR
    wall=ASSET+"#interosseous-membrane-tissue" if kind=="membrane" else WALL
    resolution=56 if kind=="whole" else 48
    iri=ASSET if kind=="whole" else ASSET+"#"+kind+"-same-frame-source"
    rows.append(invoke("sealed","manifold.seal_sdf_brick_10d",f'''{{mesh:registered.mesh,entity_iri:"{iri}",
        wall_iri:"{wall}",lumen_iri:"{lumen}",resolution:{resolution},padding:0.003,narrow_band_voxels:4.0}}'''))
    leaf=STEM if kind=="whole" else KEYS[kind]
    outputs={leaf+".sdfb":"sealed.field",leaf+".10d":"sealed.asset"}
    if kind=="whole":
        rows.append(invoke("rigged","kinetics.compile_skl2_rig",f'{{source:sealed.asset,joints:{joint_code(JOINTS)}}}'))
        outputs[leaf+".10d"]="rigged.container_10d"
    for i,(name,(owner,plane)) in enumerate(PLANES.items()):
        if owner!=kind: continue
        cut=f"cut_{i}"
        rows.append(invoke(cut,"manifold.configure_interactive_cutaway",f'{{source:sealed.asset,plane_abcd:{json.dumps(plane)}}}'))
        outputs["sections/"+name+".json"]=cut+".descriptor"
    base.execute_vibe(RUN/"fields"/kind,base.source(rows,outputs),"native.hmc",[("mesh","10d",mesh)])

def main():
    all_=("whole","medullary-radius","medullary-ulna","aperture","membrane")
    if sys.argv[1]=="convert":
        with ThreadPoolExecutor(max_workers=3) as executor:
            print(list(executor.map(convert,all_)))
    elif sys.argv[1]=="fields":
        for key in (sys.argv[2:] or all_):
            fields(key)

if __name__=="__main__":
    main()

