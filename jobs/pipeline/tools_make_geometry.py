"""One-off: builds pipeline/oregon_counties.json (simplified county outlines for the map) from the us-atlas TopoJSON.
Usage: python3 tools_make_geometry.py /path/to/counties-10m.json"""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from areas import OREGON_FIPS
T = json.load(open(sys.argv[1])); sc, tr = T['transform']['scale'], T['transform']['translate']
def arc(i):
    a = T['arcs'][i if i >= 0 else ~i]; x = y = 0; out = []
    for dx, dy in a:
        x += dx; y += dy; out.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    return out if i >= 0 else out[::-1]
def ring(ids):
    pts = []
    for i in ids:
        a = arc(i); pts += a if not pts else a[1:]
    return pts
def area(r): return abs(sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))) / 2
def simplify(r, tol):          # Douglas-Peucker
    if len(r) < 3: return r
    (x1, y1), (x2, y2) = r[0], r[-1]; dmax, idx = 0, 0
    for i in range(1, len(r) - 1):
        x0, y0 = r[i]; den = math.hypot(x2 - x1, y2 - y1) or 1e-12
        d = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1) / den
        if d > dmax: dmax, idx = d, i
    if dmax > tol: return simplify(r[:idx + 1], tol)[:-1] + simplify(r[idx:], tol)
    return [r[0], r[-1]]
out = {}; k = math.cos(math.radians(44))
for g in T['objects']['counties']['geometries']:
    f = str(g['id']).zfill(5)
    if f not in OREGON_FIPS: continue
    polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
    best = max((ring(p[0]) for p in polys), key=area)
    half = len(best) // 2
    s = simplify(best[:half + 1], 0.012)[:-1] + simplify(best[half:], 0.012)
    out[f] = dict(name=OREGON_FIPS[f], pts=[[round((x + 124.6) * k, 3), round(y - 41.9, 3)] for x, y in s])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oregon_counties.json'), 'w'), separators=(',', ':'))
print(len(out), 'counties', sum(len(v['pts']) for v in out.values()), 'points')
