# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from finish import HERE, EX, ROOT, ASSET, STEM, ACTIVE_PLANES, gold, reference
from geometry import MED,WINDOW,claim,write
from qualify import shell_topology
from author import RUN,KEYS
from pathlib import Path
from struct import unpack_from
import json, sys

dispatch=Path("C:/github/anatomy/working/medical-atlas/production-wave-72-dispatch")
sys.path.insert(0,str(dispatch))
from release_native import native_leaf,verify_bundle
from release_sections import examine

def pin(p):
    row=claim(Path(p))
    if len(row["path"])>=260 and not row["path"].startswith("\\\\?\\"):
        row["path"]="\\\\?\\"+row["path"]
    return row

def handoff():
    leaf=EX/(STEM+".10d")
    field=EX/(STEM+".sdfb")
    hmc=HERE/(STEM+".hmc")
    strict=HERE/"strict"/hmc.name
    va=EX/"element.q42"
    vb=EX/(STEM+".q42")
    files={k:pin(p) for k,p in dict(leaf=leaf,field=field,bundle=hmc,elementVault=va,structureVault=vb).items()}
    assert files["bundle"]["sha256"]==pin(strict)["sha256"]
    meta=native_leaf(leaf)
    assert meta["triangles"]>=5500 and meta["innerSdfbSha256"]==files["field"]["sha256"]
    raw=leaf.read_bytes()
    assert all(s.encode() in raw for s in (MED,WINDOW))
    members=verify_bundle(hmc,STEM,files)
    sections={s["member"].split("/")[-1][:-5]:s for s in examine(hmc)
              if s["member"].startswith("outputs/sections/")}
    assert all(row["sourceMember"] for row in sections.values())
    assert all(sections[name]["wallTriangles"]>=200 for name in ACTIVE_PLANES)
    assert all(sections[name]["lumenTriangles"]>=350 for name in ACTIVE_PLANES if "isolated-medullary" in name)
    assert sections["offset-axial-primary-medullary-companion"]["lumenTriangles"]>=350
    for name in ("coronal-articulated-radius-ulna","sagittal-olecranon-trochlear-notch","axial-midshaft-radioulnar-interosseous"):
        assert sections[name]["sourceMember"]=="outputs/control-sources/exact-cardinal-neutral.10d"
        assert all(g["iri"]!=MED for g in sections[name]["picks"])
    assert all(all(p["iri"]!=WINDOW for p in s["picks"]) for s in sections.values())
    assert sections["offset-coronal-proximal-interosseous-open-interval"]["lumenTriangles"]==0
    assert sections["axial-midshaft-membrane-tissue-control"]["wallTriangles"]>=200
    topo=shell_topology(leaf)
    mesh_screen=json.loads((RUN/"repaired/triangle-crossings.json").read_text(encoding="utf8"))
    assert not mesh_screen["nonAdjacentCrossings"]
    assert not any(topo[k] for k in ("boundaryEdges","nonmanifoldEdges","unbalanced"))
    views={enum:pin(HERE/"preview"/filename) for enum,filename in (
       ("front","front-view-assumed.png"),("side","side-view-assumed.png"),
       ("threeQuarter","three-quarter-view-assumed.png"))}
    visual=HERE/"preview/review-receipt.json"
    assert files["leaf"]["sha256"] in visual.read_text(encoding="utf8")
    engineering=RUN/"signed-geometric-qualification.json"
    medullary=RUN/"primary-medullary-qualification.json"
    materials=RUN/"osteological-skl2-properties.json"
    medullary_readback=json.loads(medullary.read_text())
    assert medullary_readback["source"]["sha256"]==files["leaf"]["sha256"]
    assert medullary_readback["nativeAggregateMedullaryTriangles"]>=350
    evidence=json.loads(engineering.read_text(encoding="utf8"))
    scope=("Articulated left adult female radius and ulna teaching fixture in common metric frame. Maintains a bowed radius with radial head, neck, bicipital tuberosity, sigmoid notch and styloid; full ulna with olecranon, trochlear and radial notches, coronoid, head and styloid. Two separate geometric medullary compartments. The proximal interosseous vascular interval is a measured open passage; exact midshaft section retains actual membrane tissue.")
    open_scope=("Same-donor alignment, parameterized membrane mechanics, articular cartilage and humeral/carpal contacts, full physiologic motion, vascular flow, clinical use and visitor validation remain open. Bone marrow occupies medullary compartments in vivo. Proximal interosseous aperture had zero exact enclosed mesh contours; 1,020 legacy region-2 triangles in diagnostic excluded from qualification because raster sampling linked separate boundaries.")
    candidates=[gold,reference,strict,visual,engineering,HERE/"preview.log",
                HERE/"verify.log",HERE/"produce.log",HERE/"reopen.log",ROOT/"geometry-a/registration.json",
                HERE/"native-model-validation.json",HERE/"model-parameter-ledger.json",medullary,materials,ROOT/"geometry-b/anatomic-registration.json",
                ROOT/"geometry-b/registered-attachment-clearance.json",RUN/"repaired/triangle-crossings.json",
                RUN/"motion/motion-receipt.json"]
    candidates.extend(p for p in ROOT.glob("*.py"))
    candidates.extend((RUN/"motion").glob("*-collision-screen.json"))
    candidates.extend(p for p in (HERE/"semantics").iterdir() if p.is_file())
    candidates.extend(p for p in EX.rglob("*") if p.is_file())
    candidates.extend([RUN/"fields/aperture/export/sections/oblique-proximal-interosseous-oblique-cord-aperture.json",
                       RUN/"repaired/field-open/produce.log",RUN/"osteological-controls/produce.log",RUN/"neutral-exact-controls/produce.log",RUN/"primary-medullary-selected-controls/produce.log",RUN/"clean-primary-plane.json",RUN/"neutral-cardinal-registration-proof.json"])
    candidates.extend(p for p in (ROOT/"geometry-b").glob("*.obj"))
    candidates.extend([RUN/"exact-proximal-route.json",RUN/"exact-cardinal-contours.json",RUN/"proper-crossing-screen.json"])
    artifacts={r["path"]:r for r in [*files.values(),*views.values(),*(pin(p) for p in candidates)]}
    result=dict(job="LIMB-FOREARM-BONES",assetId=ASSET,producer="w73-p6-limb-forearm-radius-ulna",
                candidateRun="canonical",memberKey="outputs/"+STEM+".10d",scope=scope,openScope=open_scope,
                canonicalFiles=files,threeViews=views,strictHmc=pin(strict),reopenMatch=True,strictReopenMatch=True,
                nativeLeaf=meta,nativeBundle=members,meshTopology=topo,sections=sections,
                primaryMedullaryNativeReview=medullary_readback,osteologicalTissueClaims=pin(materials),
                compartmentOccupancy="osteological-medullary-canal-in-vivo-marrow-occupied",
                openApertureReview=dict(genuineClosedLumenTriangles=0,diagnosticRasterTrianglesExcluded=1020,
                                        rawNeutralExteriorRasterTriangles=sections["offset-coronal-proximal-interosseous-open-interval"]["lumenTriangles"],
                                        treatment="anatomical-open-space",route=evidence["interval"]),
                artifacts=list(artifacts.values()),clinicalStatus="held-pending-qualified-review")
    write(ROOT/"producer-handoff.json",**result)
    write(ROOT/"selection.json",job=result["job"],assetId=ASSET,producer=result["producer"],
          mode="native-supervised",packageRoot=str(ROOT),files=files,threeViews=views,
          strictHmc=pin(strict),scope=scope,openScope=open_scope,reviewEvidence=[pin(engineering),pin(visual),pin(medullary),pin(materials)])

if __name__=="__main__":
    handoff()











