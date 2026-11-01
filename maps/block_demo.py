"""block_demo.py - "road closed -> new route", like Google Maps.
Same map and settings as multi_route.py (robot half-width 0.15 m, keep-away 0.35 m).
1. Plan 3 routes (same method as multi_route.py). The robot takes the shortest.
2. Put a person on the map (by default: the narrowest spot of the shortest route).
   In the real system this position would come from YOLO (what) + depth camera (how far).
3. Mark the person as an obstacle, check which routes are now blocked,
   and switch to the shortest route that is still open.
Run:  python3 block_demo.py                -> goal (-2.04, 0.3), person placed automatically
      python3 block_demo.py GX GY X Y     -> goal (GX, GY), person at (X, Y) in meters
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import heapq

RES = 0.05; ORIGIN = (-3.62, -1.68)        # from room_1024_slow.yaml
ROBOT_HALF = 0.15; SOFT = 0.35             # same as multi_route.py
PERSON_R = 0.25                            # m  a standing person, about 50 cm across
im = np.array(Image.open('room_1024_slow.pgm')); H, W = im.shape

def cell(x, y): return (H - 1 - int((y - ORIGIN[1]) / RES), int((x - ORIGIN[0]) / RES))
def world(r, c): return (ORIGIN[0] + (c + .5) * RES, ORIGIN[1] + (H - 1 - r + .5) * RES)

def make_cost(blocked):
    dist = ndi.distance_transform_edt(~blocked) * RES
    cost = 1.0 + 4.0 * np.clip((SOFT - dist) / (SOFT - ROBOT_HALF), 0, 1)
    cost[dist < ROBOT_HALF] = np.inf
    return cost, dist

def astar(cost, s, g):
    nb = [(-1,0,1),(1,0,1),(0,-1,1),(0,1,1),(-1,-1,1.414),(-1,1,1.414),(1,-1,1.414),(1,1,1.414)]
    openq = [(0, 0, s)]; came = {s: None}; gsc = {s: 0}
    while openq:
        _, gc, u = heapq.heappop(openq)
        if u == g: break
        if gc > gsc[u]: continue
        for dr, dc, step in nb:
            v = (u[0] + dr, u[1] + dc)
            if not (0 <= v[0] < H and 0 <= v[1] < W) or not np.isfinite(cost[v]): continue
            ng = gc + step * cost[v]
            if ng < gsc.get(v, 1e18):
                gsc[v] = ng; came[v] = u
                heapq.heappush(openq, (ng + math.hypot(v[0]-g[0], v[1]-g[1]), ng, v))
    if g not in came: return None
    p = []; u = g
    while u is not None: p.append(u); u = came[u]
    return p[::-1]

def length_m(p): return sum(math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(p, p[1:])) * RES

def three_routes(cost, s, g):          # same penalty method as multi_route.py
    routes, bands, work = [], [], cost.copy()
    for _ in range(8):
        if len(routes) == 3: break
        p = astar(work, s, g)
        if p is None: break
        band = np.zeros((H, W), bool)
        for r, c in p: band[r, c] = True
        band = ndi.binary_dilation(band, iterations=5)
        if all(np.mean([not qb[r, c] for r, c in p]) >= 0.4 for qb in bands):
            routes.append(p); bands.append(band)
        work[band & np.isfinite(work)] += 15.0
    return sorted(routes, key=length_m)

walls = im != 254
cost, dist = make_cost(walls)
start = cell(0.0, 0.0)
if not np.isfinite(cost[start]):
    rr, cc = np.where(np.isfinite(cost)); k = np.argmin((rr-start[0])**2 + (cc-start[1])**2); start = (rr[k], cc[k])
gx, gy = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) >= 3 else (-2.04, 0.3)
goal = cell(gx, gy)

routes = three_routes(cost, start, goal)
cols = [(30, 120, 255), (40, 170, 60), (240, 140, 0)]
names = ['Blue', 'Green', 'Orange']
print('BEFORE: robot takes the shortest route')
for i, p in enumerate(routes): print(f'  {names[i]}: {length_m(p):.2f} m')

# person: given, or the narrowest point in the middle part of the blue route
if len(sys.argv) >= 5:
    person = cell(float(sys.argv[3]), float(sys.argv[4]))
else:
    # a spot that ONLY the blue route uses (at least 0.5 m from the other routes),
    # the narrowest such spot -> a person there closes blue but not the others
    others = np.zeros((H, W), bool)
    for p in routes[1:]:
        for r, c in p: others[r, c] = True
    far = ndi.distance_transform_edt(~others) * RES >= 0.5
    only_blue = [rc for rc in routes[0] if far[rc]]
    person = min(only_blue, key=lambda rc: dist[rc])
px, py = world(*person)
rr, cc = np.ogrid[:H, :W]
person_disc = (rr - person[0])**2 + (cc - person[1])**2 <= (PERSON_R / RES)**2
cost2, _ = make_cost(walls | person_disc)

open_routes = [i for i, p in enumerate(routes) if all(np.isfinite(cost2[r, c]) for r, c in p)]
print(f'PERSON at ({px:.2f}, {py:.2f}) m')
for i in range(len(routes)):
    print(f'  {names[i]}: {"open" if i in open_routes else "BLOCKED"}')
choice = open_routes[0] if open_routes else None
if choice is not None:
    print(f'AFTER: robot switches to {names[choice]} ({length_m(routes[choice]):.2f} m)')
else:
    print('AFTER: all 3 routes blocked')
fresh = astar(cost2, start, goal)
print('Check: fresh search with the person on the map:',
      f'{length_m(fresh):.2f} m' if fresh else 'no route')

# ---------- picture: before | after ----------
S = 5
def panel(title, chosen, show_person):
    rgb = np.stack([im]*3, -1).astype(np.uint8)
    img = Image.fromarray(rgb).resize((W*S, H*S), Image.NEAREST); d = ImageDraw.Draw(img)
    for i, p in enumerate(routes):
        pts = [((c + .5) * S, (r + .5) * S) for r, c in p]
        blocked = show_person and i not in open_routes
        if blocked:   # dashed, thin = closed
            for k in range(0, len(pts) - 1, 4): d.line(pts[k:k+2], fill=cols[i], width=2)
        else:
            d.line(pts, fill=cols[i], width=8 if i == chosen else 3)
    for (r, c), t, col in [(start, 'START', (0,0,0)), (goal, 'GOAL', (200,0,0))]:
        x, y = (c + .5) * S, (r + .5) * S
        d.ellipse([x-8, y-8, x+8, y+8], fill=col); d.text((x+10, y-7), t, fill=col)
    if show_person:
        x, y = (person[1] + .5) * S, (person[0] + .5) * S; R = PERSON_R / RES * S
        d.ellipse([x-R, y-R, x+R, y+R], fill=(200, 0, 160))
        d.text((x-22, y-R-16), 'PERSON', fill=(200, 0, 160))
    pad = 44
    out = Image.new('RGB', (img.width, img.height + pad), 'white'); out.paste(img, (0, pad))
    dd = ImageDraw.Draw(out); dd.text((8, 6), title[0], fill='black'); dd.text((8, 24), title[1], fill=cols[chosen] if chosen is not None else 'black')
    return out
a = panel(('BEFORE: 3 routes, robot takes the shortest (thick line)',
           f'{names[0]} {length_m(routes[0]):.2f} m'), 0, False)
b = panel((f'AFTER: person stands on the route -> dashed = blocked',
           f'robot switches to {names[choice]} {length_m(routes[choice]):.2f} m' if choice is not None else 'all blocked'),
          choice, True)
canvas = Image.new('RGB', (a.width * 2 + 20, a.height), 'white')
canvas.paste(a, (0, 0)); canvas.paste(b, (a.width + 20, 0))
canvas.save('block_demo.png')
print('saved block_demo.png')
