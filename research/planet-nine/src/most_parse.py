"""Parse an IRSA MOST (ZTF) fixed-width result page into CSV, using the column bars of the header line.
usage: most_parse.py in.html out.csv"""
import sys, re, io, pandas as pd
lines = open(sys.argv[1], errors='replace').read().splitlines()
h = next(l for l in lines if l.startswith('|') and 'ra_obj' in l)
bars = [m.start() for m in re.finditer(r'\|', h)]
names = [h[a + 1:b].strip() for a, b in zip(bars[:-1], bars[1:])]
spec = list(zip(bars[:-1], bars[1:]))
data = [l for l in lines if re.match(r'^\s+[0-9.]+\s+-?[0-9.]+\s', l)]
D = pd.read_fwf(io.StringIO('\n'.join(data)), colspecs=spec, names=names)
D.to_csv(sys.argv[2], index=False)
print(sys.argv[1], len(D), 'rows')
