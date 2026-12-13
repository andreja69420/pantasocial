"""NOIRLab Astro Data Lab query helper (query-manager REST endpoint, anonymous, native SQL)."""
import requests, time, io, csv, sys
URL = 'https://datalab.noirlab.edu/query/query'
HDR = {'X-DL-AuthToken': 'anonymous.0.0.anon_access'}
def tap(query, retries=6, timeout=1800, fmt='csv'):
    err = None
    for k in range(retries):
        try:
            r = requests.get(URL, headers=HDR, params={'sql': query, 'ofmt': 'csv', 'async': 'false'}, timeout=timeout)
            t = r.text
            if r.status_code == 200 and not t.startswith('Error') and 'QUERY_STATUS" value="ERROR' not in t[:3000]:
                return t
            err = f'{r.status_code} {t[:200]}'
            if 400 <= r.status_code < 500 or t.startswith('Error: 400'):
                raise RuntimeError(err)
        except Exception as e:
            err = repr(e)
        print(f'[query retry {k+1}] {err[:200]!r}', file=sys.stderr, flush=True)
        time.sleep(10 * (k + 1))
    raise RuntimeError(err)
def tap_rows(query, **kw):
    rd = list(csv.reader(io.StringIO(tap(query, **kw))))
    return rd[0], rd[1:]
