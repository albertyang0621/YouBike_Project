"""Restore missing fixed inputs from their recorded official URLs and SHA-256.
Never overwrite an existing raw input. Refuse a changed public download.
"""
from pathlib import Path
import json,hashlib,urllib.request
ROOT=Path(__file__).resolve().parents[1]
def main():
    items=json.loads((ROOT/"data/source_manifest.json").read_text())
    for item in items:
        path=ROOT/item["path"]
        if path.exists():
            actual=hashlib.file_digest(path.open("rb"),"sha256").hexdigest()
            if actual!=item["sha256"]: raise ValueError(f"Existing input hash differs: {path.name}")
            print("Verified",path.name);continue
        path.parent.mkdir(parents=True,exist_ok=True)
        temp=path.with_suffix(path.suffix+".part")
        request=urllib.request.Request(item["url"],headers={"User-Agent":"StatSoft academic project"})
        try:
            with urllib.request.urlopen(request,timeout=90) as r,temp.open("wb") as f:
                while block:=r.read(1024*1024): f.write(block)
            actual=hashlib.file_digest(temp.open("rb"),"sha256").hexdigest()
            if actual!=item["sha256"]:
                raise ValueError(f"Official resource changed: {path.name}. Keep the bundled snapshot or review a new version; do not mix periods.")
            temp.replace(path);print("Downloaded and verified",path.name)
        finally:
            if temp.exists(): temp.unlink()
if __name__=="__main__": main()
