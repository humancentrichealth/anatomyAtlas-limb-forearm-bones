# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ASSET,MED

def terms():
    return f"""
<{ASSET}> atlas:compartmentOccupancy "osteological-medullary-canal-in-vivo-marrow-occupied" ;
    atlas:osteologicalTissueStratum atlas:periosteum, atlas:cortical_diaphysis, atlas:trabecular_metaphysis, atlas:endosteal_medullary_cavity .
<{MED}> atlas:compartmentOccupancy "osteological-medullary-canal-in-vivo-marrow-occupied" ;
    atlas:geometricStatus "exposed marrow compartment for osteological teaching" .
atlas:periosteum a atlas:TissueStratum ; rdfs:label "periosteum" ; atlas:geometryScope "outer anatomical surface relationship" .
atlas:cortical_diaphysis a atlas:TissueStratum ; rdfs:label "cortical diaphysis" ; atlas:geometryScope "solid reconstructed cortical envelope" .
atlas:trabecular_metaphysis a atlas:TissueStratum ; rdfs:label "trabecular metaphysis" ; atlas:geometryScope "simplified cancellous bulk; individual trabeculae omitted" .
atlas:endosteal_medullary_cavity a atlas:TissueStratum ; rdfs:label "endosteal medullary cavity" ; atlas:geometryScope "two disjoint hollow native shaft compartments with modeled endosteal surfaces" .
<{ASSET}#teaching-mineral-and-trabecular-assumptions> a atlas:EngineeringTeachingAssumption ;
  atlas:claimBasis "ModelAssumption" ; dc:creator "Timothy Charles Holborn" ;
  rdfs:comment "The teaching material values are authored constants, carrying no donor, modality, clinical calibration, or subject measurement." .
<{ASSET}#left-ulna> atlas:skl2JointIndex 1 ; atlas:cortical_bmd_mg_cm3 1050 ; atlas:trabecular_bv_tv 0.22 ; atlas:parameterProvenance <{ASSET}#teaching-mineral-and-trabecular-assumptions> .
<{ASSET}#left-radius-pronation-supination> atlas:skl2JointIndex 2 ; atlas:cortical_bmd_mg_cm3 1050 ; atlas:trabecular_bv_tv 0.22 ; atlas:parameterProvenance <{ASSET}#teaching-mineral-and-trabecular-assumptions> .
"""

