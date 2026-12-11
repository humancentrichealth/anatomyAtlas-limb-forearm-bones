# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from pathlib import Path
from struct import unpack_from
from collections import Counter
from hashlib import sha256

ROOT=Path(__file__).resolve().parent
ATLAS=Path("C:/github/anatomy/working/medical-atlas")
FILES={
    "radius": ATLAS/"production-wave-16/evidence/forearm/left-radius/r3/dist/left-radius.10d",
    "ulna": ATLAS/"production-wave-09/left-ulna/members/left-ulna.10d",
}
EXPECTED={
    "radius":"724349e134fc3496790f50ef93bdc35b280c0ad9e2282a04a3db58544810d2b6",
    "ulna":"2468e3a86f440dae4e79050cd2ccfe174729176eccb0b1177b5ef3320a29b180",
}

def decode(path):
    data=path.read_bytes()
    offset,count=unpack_from("<II",data,56)
    start,size=next(unpack_from("<II",data,offset+24*i+4) for i in range(count) if data[offset+24*i]==1)
    mesh=data[start:start+size]
    flags, nv,nf=unpack_from("<H2xII",mesh,0)
    lo,hi=unpack_from("<3f",mesh,12),unpack_from("<3f",mesh,24)
    coords=[tuple(a+(b-a)*v/65535 for a,b,v in zip(lo,hi,unpack_from("<3H",mesh,40+6*i))) for i in range(nv)]
    spec,width=("<3H",6) if flags&1 else ("<3I",12)
    faces=[unpack_from(spec,mesh,40+6*nv+width*i) for i in range(nf)]
    return coords,faces

if __name__ == "__main__":
    for bone,p in FILES.items():
        digest=sha256(p.read_bytes()).hexdigest()
        assert EXPECTED[bone]==digest
        coords,faces=decode(p)
        edges=Counter(tuple(sorted(e)) for a,b,c in faces for e in ((a,b),(b,c),(c,a)))
        print(bone,len(coords),len(faces),Counter(edges.values()),list(zip(map(min,zip(*coords)),map(max,zip(*coords)))))
