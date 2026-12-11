# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Exact planes from same-surface technical controls, with per-canal canonical qualification."""
from author import RUN,STEM,PLANES,NOTICE,base,invoke
from primary_select import primary_folder
import json,sys
from pathlib import Path

neutral=RUN/"repaired/field-whole/export"/(STEM+".10d")
canonical=primary_folder()/"export"/(STEM+".10d")
def run(which):
    selected=[(name,plane) for name,(kind,plane) in PLANES.items() if kind=="whole"] if which=="neutral" else []
    if which=="chosen":
        v=json.loads((RUN/"clean-primary-plane.json").read_text())
        selected=[(v["descriptor"],v["plane"])]
    elif which!="neutral":
        selected=[(f"offset-axial-primary-medullary-{i}",[0,1,0,-float(y)]) for i,y in enumerate(sys.argv[2:])]
    rows=[NOTICE,'requires [capability("capability.invoke")];']
    outputs={}
    for i,(name,plane) in enumerate(selected):
        key="cut_"+str(i)
        rows.append(invoke(key,"manifold.configure_interactive_cutaway",f'{{source:"whole",plane_abcd:{json.dumps(plane)}}}'))
        outputs[f"sections/{name}.json"]=key+".descriptor"
    folder=RUN/("neutral-exact-controls" if which=="neutral" else "primary-medullary-selected-controls" if which=="chosen" else "primary-medullary-offset-controls")
    base.execute_vibe(folder,base.source(rows,outputs),"controls.hmc",[("whole","10d",neutral if which=="neutral" else canonical)])
if __name__=="__main__":
    run(sys.argv[1])

