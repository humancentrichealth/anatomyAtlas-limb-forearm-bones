# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from pathlib import Path
from itertools import product
import math
import ast
from geometry import ROOT,claim,write
from sources import decode
from author import RUN,STEM

# Run Wave 64's accepted nonadjacent proper crossing screen on this registered source.
origin=ROOT.parent.parent/"anatomy-wave64/card-four-chamber-heart-r2/plane-study.py"
code=ast.parse(origin.read_text(encoding="utf-8-sig"))
screen=next(x for x in code.body if isinstance(x,ast.FunctionDef) and x.name=="surface_pair_screen")
folder=next((RUN/"repaired/source-whole").glob("*.10d"))
namespace={"HERE":ROOT,"SLUG":STEM,"math":math,"product":product,
           "decode_geometry":lambda _:decode(folder),
           "save":lambda _,row:write(RUN/"repaired/triangle-crossings.json",source=claim(folder),methodSource=claim(origin),**row)}
exec(compile(ast.Module(body=[screen],type_ignores=[]),str(origin),"exec"),namespace)
namespace["surface_pair_screen"]()


