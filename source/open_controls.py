# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Search a short real axial-depth interval for a neutral open-surface tissue cut."""
from author import RUN,base,invoke,NOTICE
import json
src=RUN/"repaired/field-open/export/proximal-interosseous-open-interval.10d"
out_dir=RUN/"repaired/open-controls"
rows=[NOTICE,'requires [capability("capability.invoke")];']
outputs={}
for i,z in enumerate((-.0014,-.0008,-.0004,.0004,.0008,.0014)):
    name=f"control_{i}"
    plane=json.dumps([0,0,1,-z])
    rows.append(invoke(name,"manifold.configure_interactive_cutaway",f'{{source:"interval",plane_abcd:{plane}}}'))
    outputs[f"sections/offset-{i}.json"]=name+".descriptor"
base.execute_vibe(out_dir,base.source(rows,outputs),"controls.hmc",[("interval","10d",src)])
for p in sorted((out_dir/"export/sections").glob("*.json")):
    v=json.loads(p.read_text());print(p.name,v["plane_abcd"],v["cut_wall_triangles"],v["lumen_triangles"])
