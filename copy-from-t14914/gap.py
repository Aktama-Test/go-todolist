import json
import sys
from datetime import datetime


def ts(s):
    s = s.rstrip('Z')
    head, _, frac = s.partition('.')
    return datetime.fromisoformat(f'{head}.{(frac + "000000")[:6]}' if frac else head)


vertices = {}
for line in open(sys.argv[1]):
    line = line.strip()
    if not line.startswith('{'):
        continue
    for v in json.loads(line).get('vertexes') or []:
        cur = vertices.setdefault(v['digest'], {'name': v.get('name', '')})
        for k in ('started', 'completed'):
            if v.get(k):
                cur[k] = v[k]

gen = [v for v in vertices.values() if v['name'].startswith('[gen-') and 'completed' in v]
copy = [v for v in vertices.values() if 'COPY --from=gen' in v['name'] and 'started' in v]
if not gen or not copy:
    sys.exit('gen or COPY vertex not found')
last_gen = max(gen, key=lambda v: ts(v['completed']))
c = copy[0]
gap = (ts(c['started']) - ts(last_gen['completed'])).total_seconds()
copy_secs = (ts(c['completed']) - ts(c['started'])).total_seconds() if 'completed' in c else float('nan')
print(f'last gen step: {last_gen["name"][:60]}')
print(f'gap before COPY: {gap:.1f}s   COPY itself: {copy_secs:.1f}s')
