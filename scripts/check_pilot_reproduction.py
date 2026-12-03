#!/usr/bin/env python3
"""Check the numerical pilot summary and all 37 figure pairs after reproduction."""
import argparse, json, math
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('reference',type=Path);p.add_argument('rerun',type=Path);a=p.parse_args()
x=json.loads((a.reference/'tables/summary.json').read_text());y=json.loads((a.rerun/'tables/summary.json').read_text())
assert x.keys()==y.keys()
for k in x:
    if isinstance(x[k],int): assert x[k]==y[k],(k,x[k],y[k])
    else: assert math.isclose(x[k],y[k],rel_tol=1e-9,abs_tol=1e-8),(k,x[k],y[k])
for n in range(1,38):
    for ext in ('png','pdf'):
        f=a.rerun/'figures'/f'{n:02d}.{ext}';assert f.is_file() and f.stat().st_size>100,(n,ext)
assert (a.rerun/'Watersheds_Food_Systems_Research_Report.pdf').stat().st_size>1000
print('PASS: archived pilot numerical summary reproduced; all 37 figure pairs and report present.')
