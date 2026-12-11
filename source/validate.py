# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
import json
import os
import subprocess
from finish import HERE,EX,ASSET,STEM,ROOT,HEADER,ACTIVE_PLANES
from sources import decode
from geometry import write,claim,COPYRIGHT,LICENSE,LICENSE_URL
from author import base,JOINTS

strata={
"L0":"Signed distance fields in a shared metric forearm frame",
"L1":"SKL2 coupled radioulnar axis and fixed ulnar anchor",
"L2":"Geometric interosseous membrane and proximal oblique cord",
"L3":"Molecular kinetics outside the geometric teaching chart",
"L4":"Cortical envelopes and modeled marrow compartments",
"L5":"Ecological scale outside this reference",
"L6":"L6QuantumPhysics",
"L6QuantumPhysics":"Quantum-scale geometry outside this reference",
}

def manifest():
    folder=HERE/"semantics"
    path=folder/"manifest.q42.yaml"
    body=HEADER+f"""schema: yaml-ld-q42/v2
assetId: "{ASSET}"
asset_id: "{ASSET}"
jobId: LIMB-FOREARM-BONES
type: HumanAnatomy
status: engineering-candidate
qualityProfile: production16
frame:
  unit: metre
  axes: [lateral, superior, anterior]
  laterality: left
compartmentOccupancy: osteological-medullary-canal-in-vivo-marrow-occupied
osteologicalStrata: [periosteum, cortical_diaphysis, trabecular_metaphysis, endosteal_medullary_cavity]
asset:
  geometry: {STEM}.10d
  field: {STEM}.sdfb
  semantics: element.q42
hmc:
  geometry: outputs/{STEM}.10d
  field: outputs/{STEM}.sdfb
  semanticVault: outputs/{STEM}.q42
  sections: outputs/sections
sections:
"""
    for name,(source,plane) in ACTIVE_PLANES.items():
        body+=f"  - key: {name}\n    plane: {plane}\n    sourceRole: {source}\n    descriptor: outputs/sections/{name}.json\n"
    selected=ROOT/"native-a/clean-primary-plane.json"
    if selected.is_file():
        plane=json.loads(selected.read_text())["plane"]
        body+=f"  - key: offset-axial-primary-medullary-companion\n    plane: {plane}\n    sourceRole: actual-canonical-primary\n    descriptor: outputs/sections/offset-axial-primary-medullary-companion.json\n"
    body+="strata:\n"+"".join(f"  {k}: {v}\n" for k,v in strata.items())
    body+=f"rights:\n  copyright: {COPYRIGHT}\n  license: {LICENSE}\n  licenseIri: {LICENSE_URL}\n"
    path.write_text(body,encoding="utf8")

def validate():
    manifest()
    leaf=EX/(STEM+".10d")
    p,_=decode(leaf)
    y_formula=max(pt[1] for pt in p)-min(pt[1] for pt in p)
    r=[dict(source_id=ASSET,kind="q42_assertion")]
    qudt="http://qudt.org/vocab/unit/"
    def f(name,value,basis="Derived",unit=""):
        return dict(name=name,value=value,claim_basis=basis,**({"qudt_unit":qudt+unit} if unit else {}),
                    **({"references":r} if basis!="Unknown" else {}))
    fields=[
        f("height_or_length_m",y_formula,unit="M"),
        f("body_mass_kg",dict(status="unknown",reason="No donor mass estimate."),"Unknown","KiloGM"),
        f("cortical_bmd_g_cm3",1.05,"ModelAssumption","GM-PER-CentiM3"),
        f("kinematic_solver_regime",dict(encoded=0,joints=len(JOINTS))),
        f("joint_swing_twist_limits",dict(teachingTwistRad=[-.7,.7],replayDemonstrationDegrees=[-12,12]),"ModelAssumption","RAD"),
        f("musculotendon_actuation_pathways",dict(status="inapplicable",reason="Passive engineering rig; no actuator simulation.",encodedPathways=0),"Described"),
        f("multiscale_strata_l0_l6",{k:v for k,v in strata.items() if k!="L6QuantumPhysics"}),
    ]
    sem=HERE/"semantics"
    ledger=HERE/"model-parameter-ledger.json"
    write(ledger,subjectClass="HumanAnatomy",fields=fields,bindings=[claim(x) for x in (leaf,sem/"element.n3",sem/"shape.shacl.ttl",sem/"manifest.q42.yaml")])
    args=dict(subject_class="HumanAnatomy",asset_10d_path=str(leaf),fields=fields,
             data_ttl=(sem/"element.n3").read_text(encoding="utf8"),shapes_ttl=(sem/"shape.shacl.ttl").read_text(encoding="utf8"))
    reqs=[
       {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"w73-p6-native-audit","version":"1"}}},
       {"jsonrpc":"2.0","method":"notifications/initialized"},
       {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synth_validate_model","arguments":args}},
    ]
    assert base.sha(base.SYNTH)==base.SYNTH_SHA
    env=dict(os.environ,SYNTH_INPUT_ROOT=r"C:\github",SYNTH_OUTPUT_ROOT=str(ROOT))
    proc=subprocess.run([str(base.SYNTH),"mcp"],cwd=ROOT,env=env,input="\n".join(map(json.dumps,reqs))+"\n",
                        capture_output=True,encoding="utf8",timeout=180,check=True)
    response=next(item["result"] for line in proc.stdout.splitlines() if line.startswith("{")
                  if (item:=json.loads(line)).get("id")==2)
    result=response.get("structuredContent") or json.loads(response["content"][0]["text"])
    write(HERE/"native-model-validation.json",nativeValidation=result,parameterLedger=claim(ledger))
    assert result.get("status")=="pass" and result.get("populated_required")==7,result

if __name__=="__main__":
    import sys
    (manifest if sys.argv[1:]==["manifest"] else validate)()



