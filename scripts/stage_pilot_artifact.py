#!/usr/bin/env python3
"""Stage an exact archived historical workflow artifact, not a live download."""
import argparse, hashlib, json, zipfile
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name');p.add_argument('run_id');p.add_argument('destination',type=Path)
    a=p.parse_args()
    source=Path(__file__).resolve().parents[1]/'pilot_artifacts'
    entries=json.loads((source/'manifest.json').read_text())
    match=[x for x in entries if x['name']==a.name and str(x['run_id'])==a.run_id]
    if len(match)!=1: raise ValueError('Unknown or ambiguous historical artifact')
    item=match[0];zpath=source/item['file'];digest=hashlib.sha256(zpath.read_bytes()).hexdigest()
    if digest!=item['sha256']: raise ValueError(f'Checksum mismatch: {zpath}')
    a.destination.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(zpath) as z:
        if z.testzip(): raise ValueError('Corrupt ZIP')
        for n in z.namelist():
            dest=(a.destination/n).resolve()
            if not dest.is_relative_to(a.destination.resolve()): raise ValueError(f'Unsafe path {n}')
            if n.endswith('/'): dest.mkdir(parents=True,exist_ok=True); continue
            data=z.read(n)
            if dest.exists() and dest.read_bytes()!=data: raise ValueError(f'Would overwrite mismatched input: {dest}')
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    print(f'Staged verified artifact {item["artifact_id"]} from original run {a.run_id}: {a.destination}')

if __name__=='__main__': main()
