"""Compare regenerated A-C tables with original data. Keep exact and tolerance results separate."""
from pathlib import Path
import csv
import math
import sys
from compare_results import compare

root = Path(__file__).resolve().parents[1]
runs = root / 'reproduction' / 'runs'
report = compare(root, runs)
report = report.loc[report.part.isin(['A', 'B', 'C'])].copy()
for i, row in report.iterrows():
    original = root / 'results' / ('part_' + row.part) / row.file
    dirs = sorted(runs.glob('*/part_' + row.part))
    if not dirs or row.status in ('MISSING', 'READ_ERROR'):
        report.loc[i, 'comparison'] = 'CHECK'
        continue
    generated = dirs[-1] / 'colab_out' / row.file
    def read(path):
        with path.open(encoding='utf-8-sig', newline='') as stream:
            return list(csv.reader(stream))
    a, b = read(original), read(generated)
    report.loc[i, 'run'] = dirs[-1].parent.name
    if not a or not b or len(a)!=len(b) or a[0]!=b[0] or any(len(x)!=len(y) for x,y in zip(a,b)):
        report.loc[i, 'comparison'] = 'STRUCTURE'
        continue
    mismatches = 0
    for x,y in zip(a[1:],b[1:]):
        for v,w in zip(x,y):
            if v==w:
                continue
            try:
                if math.isclose(float(v),float(w),rel_tol=1e-9,abs_tol=1e-12):
                    continue
            except ValueError:
                pass
            mismatches += 1
    report.loc[i,'out_of_tolerance'] = mismatches
    report.loc[i,'comparison'] = 'CHECK' if mismatches else 'EXACT_CELLS' if a==b else 'CLOSE'
report.to_csv(sys.stdout,index=False)
sys.exit(0 if len(report) and report.comparison.isin(['CLOSE','EXACT_CELLS']).all() else 1)
