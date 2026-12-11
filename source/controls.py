# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ASSET,STEM,COPYRIGHT,LICENSE,LICENSE_URL
from author import RUN,base,invoke,PLANES,KEYS
import json
from primary_select import primary_folder

def cut():
    paths={"whole": primary_folder()/"export"/(STEM+".10d"),
           "membrane": RUN/"repaired/field-membrane/export"/(KEYS["membrane"]+".10d")}
    chosen=dict((name,(kind,plane)) for name,(kind,plane) in PLANES.items() if kind=="whole")
    chosen["axial-midshaft-membrane-tissue-control"]=("membrane",[0,1,0,-.103])
    rows=[f"// {COPYRIGHT}\n// {LICENSE} {LICENSE_URL}",'requires [capability("capability.invoke")];']
    out={}
    for i,(name,(scope,plane)) in enumerate(chosen.items()):
        d=f"cut_{i}"
        rows.append(invoke(d,"manifold.configure_interactive_cutaway",f'{{source:"{scope}",plane_abcd:{json.dumps(plane)}}}'))
        out[f"sections/{name}.json"]=d+".descriptor"
    base.execute_vibe(RUN/"osteological-controls",base.source(rows,out),"controls.hmc",
                      [(k,"10d",p) for k,p in paths.items()])

if __name__=="__main__":
    cut()



