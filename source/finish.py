# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Wave 71 final bundle retention, byte-identical reopen, and source views."""
from geometry import ROOT,ASSET,STEM,MED,WINDOW,COPYRIGHT,LICENSE,LICENSE_URL,claim
from author import base,PLANES,KEYS,RUN,gold,reference
import json
from exact_route import main as verify_exact_open_route
from pathlib import Path
from tissue_terms import terms
from primary_select import primary_folder

HERE=ROOT/"canonical"
EX=HERE/"export"
HEADER=f"# {COPYRIGHT}\n# {LICENSE} {LICENSE_URL}\n"
ACTIVE_PLANES={n:(owner,plane) for n,(owner,plane) in PLANES.items() if owner!="aperture"}
ACTIVE_PLANES["offset-coronal-proximal-interosseous-open-interval"]=("open",[0,0,1,-.0008])

def semantic():
    folder=HERE/"semantics"
    source=HERE/"semantics-original"
    folder.mkdir(exist_ok=True)
    for name in ("shape.shex","shape.shacl.ttl","rules.n3"):
        (folder/name).write_bytes((source/name).read_bytes())
    text=(source/"element.n3").read_text(encoding="utf8")
    text="\n".join(s for s in text.splitlines() if "oblique-proximal-interosseous-oblique-cord-aperture" not in s)+"\n"
    for name in ("offset-coronal-proximal-interosseous-open-interval","axial-midshaft-membrane-tissue-control"):
        text+=(f'<{ASSET}> atlas:hasSection <{ASSET}#{name}> .\n'
               f'<{ASSET}#{name}> a atlas:NativeSection ; atlas:memberKey "outputs/sections/{name}.json" .\n')
    text+=f'<{ASSET}#offset-coronal-proximal-interosseous-open-interval> atlas:sectionTarget <{WINDOW}> .\n'
    clean=json.loads((RUN/"clean-primary-plane.json").read_text())
    text+=f'<{ASSET}> atlas:hasSection <{ASSET}#offset-axial-primary-medullary-companion> .\n'
    text+=f'<{ASSET}#offset-axial-primary-medullary-companion> a atlas:NativeSection ; atlas:memberKey "outputs/sections/offset-axial-primary-medullary-companion.json" ; atlas:sectionTarget <{MED}> ; atlas:planeABCD "{clean["plane"]}" .\n'
    (folder/"element.n3").write_text(text+terms(),encoding="utf8")
    for filename in ("element.q42",STEM+".q42"):
        if not (folder/filename).exists():
            base.native(["compile","--source",folder/"element.n3","--out",folder/filename,"--format","n3"],folder/(filename+".log"))
        for i,iri in enumerate((ASSET,MED,WINDOW)):
            base.native(["sparql","--vault",folder/filename,"--query",
                         f"SELECT ?p ?o WHERE {{ <{iri}> ?p ?o }} LIMIT 15"],folder/(filename+f"-readback-{i}.log"))

def package():
    from primary_medulla import main as verify_primary_medulla
    from osteology_native_receipt import audit as verify_osteology
    verify_primary_medulla()
    verify_osteology()
    verify_exact_open_route()
    inputs=[]
    def add(name,path,kind=None):
        assert path.is_file(),path
        inputs.append((name,kind or path.suffix.lstrip("."),path))
    for kind,label in KEYS.items():
        if kind in ("aperture","motion-radius","motion-ulna"):
            continue
        folder=(RUN/"repaired"/("field-"+kind)/"export" if kind in ("whole","membrane") else RUN/"fields"/kind/"export")
        if kind=="whole": folder=primary_folder()/"export"
        stem=STEM if kind=="whole" else label
        for ext in ("10d","sdfb"):
            add(stem+"."+ext,folder/(stem+"."+ext))
    oi=RUN/"repaired/field-open/export"
    for ext in ("10d","sdfb"):
        name="proximal-interosseous-open-interval."+ext
        add(name,oi/name)
    for name,(owner,_) in ACTIVE_PLANES.items():
        section_dir= RUN/"neutral-exact-controls/export/sections" if owner=="whole" else (
                     oi/"sections" if owner=="open" else RUN/"fields"/owner/"export/sections")
        selected= RUN/"repaired/open-controls/export/sections/offset-4.json" if owner=="open" else section_dir/(name+".json")
        add("sections/"+name+".json",selected)
    same=RUN/"repaired/field-whole/export"
    add("control-sources/exact-cardinal-neutral.10d",same/(STEM+".10d"))
    add("control-sources/exact-cardinal-neutral.sdfb",same/(STEM+".sdfb"))
    selected=json.loads((RUN/"clean-primary-plane.json").read_text())
    add("sections/offset-axial-primary-medullary-companion.json",RUN/"primary-medullary-selected-controls/export/sections"/(selected["descriptor"]+".json"))
    membrane_cut=RUN/"osteological-controls/export/sections/axial-midshaft-membrane-tissue-control.json"
    add("sections/"+membrane_cut.name,membrane_cut)
    for motion in ("radius-neutral","radius-pronation-12deg","radius-supination-12deg","ulna-fixed"):
        leaf=next((RUN/"motion"/motion).glob("*.10d"))
        add("motion/"+leaf.name,leaf)
    for document in (RUN/"motion/motion-receipt.json",RUN/"signed-geometric-qualification.json",RUN/"exact-proximal-route.json",RUN/"osteological-skl2-properties.json",RUN/"primary-medullary-qualification.json",
                     ROOT/"geometry-a/registration.json",ROOT/"geometry-b/registered-attachment-clearance.json",RUN/"repaired/triangle-crossings.json"):
        add("evidence/"+document.name,document)
    for name in ("element.n3","element.q42",STEM+".q42","shape.shex","shape.shacl.ttl","rules.n3","manifest.q42.yaml"):
        path=HERE/"semantics"/name
        add(name,path,"q42" if path.suffix==".q42" else "text")
    add("authoring/primary-seal.vibe",primary_folder()/"source.vibe","vibe")
    add("authoring/exact-cardinal-cuts.vibe",RUN/"neutral-exact-controls/source.vibe","vibe")
    add("authoring/primary-medullary-companion.vibe",RUN/"primary-medullary-selected-controls/source.vibe","vibe")
    add("authoring/proximal-open-cuts.vibe",RUN/"repaired/open-controls/source.vibe","vibe")
    for bone in ("radius","ulna"):
        add(f"authoring/{bone}-medullary-field.vibe",RUN/"fields"/("medullary-"+bone)/"source.vibe","vibe")
    blocks=[f"// {COPYRIGHT}\n// {LICENSE} {LICENSE_URL}",'requires [capability("capability.invoke")];']
    bindings=[(f"item-{i}",kind,path) for i,(_,kind,path) in enumerate(inputs)]
    entries=[(key,kind,f"item-{i}") for i,(key,kind,_) in enumerate(inputs)]
    rows=[f'{{key:"{name}",kind:"{kind}",input:"{alias}"}}' for name,kind,alias in entries]
    native_source="\n".join([*blocks,"let mut asset = {files:[",",\n".join(rows),"]};",""])
    base.execute_vibe(HERE,native_source,STEM+".hmc",bindings)
    strict=HERE/"strict"
    strict.mkdir(exist_ok=True)
    hmc=HERE/(STEM+".hmc")
    alternate=strict/hmc.name
    if not alternate.exists():
        base.native(["produce","--reopen",hmc,"--out",alternate,"--export-dir",strict/"export"],HERE/"reopen.log")
    assert claim(hmc)["sha256"]==claim(alternate)["sha256"]
    leaf=EX/(STEM+".10d")
    if not (HERE/"preview/review-receipt.json").exists():
        base.native(["preview","--asset",leaf,"--out",HERE/"preview","--hmc",hmc,"--asset-key","outputs/"+leaf.name],HERE/"preview.log")
    base.native(["verify-outputs",EX],HERE/"verify.log")

if __name__=="__main__":
    import sys
    {"semantics":semantic,"package":package}[sys.argv[1]]()










