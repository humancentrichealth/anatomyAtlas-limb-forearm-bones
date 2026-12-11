# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from itertools import product
import math,ast
from geometry import ROOT,write,claim
from author import RUN,STEM
from sources import decode
from geometry import join

reference=ROOT.parent.parent/"anatomy-wave64/card-four-chamber-heart-r2/plane-study.py"
code=ast.parse(reference.read_text(encoding="utf-8-sig"))
method=next(node for node in code.body if isinstance(node,ast.FunctionDef) and node.name=="surface_pair_screen")
run=RUN/"motion"
ulna=next((run/"ulna-fixed").glob("*.10d"))
for pose in ("radius-neutral","radius-pronation-12deg","radius-supination-12deg"):
    radius=next((run/pose).glob("*.10d"))
    namespace={"HERE":ROOT,"SLUG":STEM,"math":math,"product":product,
               "decode_geometry":lambda _:join(decode(ulna),decode(radius)),
               "save":lambda _,row:write(run/(pose+"-collision-screen.json"),u=claim(ulna),r=claim(radius),**row)}
    exec(compile(ast.Module(body=[method],type_ignores=[]),str(reference),"exec"),namespace)
    namespace["surface_pair_screen"]()
