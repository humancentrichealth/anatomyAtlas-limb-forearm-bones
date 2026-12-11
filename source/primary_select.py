# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from author import RUN,STEM
from geometry import write,claim
import json

def primary_folder():
    record=RUN/"repaired/selected-primary.json"
    if record.exists():
        row=json.loads(record.read_text())
        folder=RUN/"repaired"/row["directory"]
        assert claim(folder/"export"/(STEM+".10d"))["sha256"]==row["leaf"]["sha256"]
        return folder
    for candidate in ("field-osteological","field-osteological-retained"):
        folder=RUN/"repaired"/candidate
        leaf=folder/"export"/(STEM+".10d")
        field=folder/"export"/(STEM+".sdfb")
        if (folder/"field.hmc").is_file() and leaf.is_file() and field.is_file():
            write(record,directory=candidate,leaf=claim(leaf),field=claim(field))
            return folder
    raise FileNotFoundError("Neither closed repaired 56³ primary field is complete.")
if __name__=="__main__":
    print(primary_folder())

