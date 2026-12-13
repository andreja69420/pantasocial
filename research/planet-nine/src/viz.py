import requests, io
from astropy.io import ascii
def viz(cat, ra, dec, r_arcsec, cols='**', maxrows=200):
    p = {'-source':cat,'-c':f'{ra} {dec}','-c.rs':str(r_arcsec),'-out':cols,'-out.add':'_r','-sort':'_r',
         '-out.max':str(maxrows),'-oc.form':'dec','-mime':'tsv'}
    t = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', params=p, timeout=120).text
    lines=[l for l in t.splitlines() if l and not l.startswith('#')]
    if len(lines)<4: return None
    hdr=lines[0].split('\t'); data=[l.split('\t') for l in lines[3:]]
    return hdr,data
