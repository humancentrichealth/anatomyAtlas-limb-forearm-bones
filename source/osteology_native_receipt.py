# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from geometry import ASSET,STEM,claim,write
from primary_select import primary_folder
from author import RUN
from struct import unpack_from

def audit():
    leaf=primary_folder()/"export"/(STEM+".10d")
    data=leaf.read_bytes()
    table,count=unpack_from("<II",data,56)
    place,size=next(unpack_from("<II",data,table+24*i+4) for i in range(count) if data[table+24*i]==0x10)
    skl=data[place:place+size]
    assert skl[:4]==b"SKL2"
    joints=unpack_from("<H",skl,8)[0]
    assert joints>=8
    result={}
    for i,name in ((1,"left-ulna"),(2,"left-radius-pronation-supination")):
        pos=32+64*i
        joint_hash,parent=unpack_from("<QH",skl,pos)
        limits=unpack_from("<4f",skl,pos+16)
        bmd,bvtv=unpack_from("<2f",skl,pos+32)
        assert bmd==1050 and abs(bvtv-.22)<1e-7
        if i==2:
            assert parent==1 and limits[2]<-.69 and limits[3]>.69
        result[name]=dict(jointIndex=i,actualNativeJointKey=f"{joint_hash:016x}",iri=ASSET+"#"+name,
                          cortical_bmd_mg_cm3=bmd,trabecular_bv_tv=bvtv,twistLimitsRad=limits,parent=parent)
    write(RUN/"osteological-skl2-properties.json",source=claim(leaf),joints=result,
          parameterProvenance=ASSET+"#teaching-mineral-and-trabecular-assumptions",claimBasis="ModelAssumption",
          compartmentOccupancy="osteological-medullary-canal-in-vivo-marrow-occupied",
          tissueStrata=["periosteum","cortical_diaphysis","trabecular_metaphysis","endosteal_medullary_cavity"])

if __name__=="__main__":
    audit()
