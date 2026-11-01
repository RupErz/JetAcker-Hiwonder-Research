"""multi_route.py — "Google Maps" style route options on a saved robot map.
1. Load the SLAM map (.pgm, 5 cm cells).
2. Grow every wall/object by the robot's half-width (it can't drive there),
   and add a soft 'keep-away' cost near obstacles (like Nav2's purple zone).
3. Find the cheapest route (A* search).
4. Make the cells of that route expensive and search again -> a different route.
   Repeat to get up to 3 genuinely different options.
"""
import heapq, math, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

RES = 0.05; ORIGIN = (-3.62, -1.68)        # from room_1024_slow.yaml
ROBOT_HALF = 0.15                          # m  (robot half-width + small margin)
SOFT = 0.35                                # m  keep-away zone
im = np.array(Image.open('room_1024_slow.pgm')); H, W = im.shape
free = im == 254
blocked = ~free                            # occupied or unknown = not allowed
dist = ndi.distance_transform_edt(~blocked) * RES   # distance (m) to nearest obstacle
hard = dist < ROBOT_HALF
cost = 1.0 + 4.0 * np.clip((SOFT - dist) / (SOFT - ROBOT_HALF), 0, 1)
cost[hard] = np.inf

def cell(x, y): return (H - 1 - int((y - ORIGIN[1]) / RES), int((x - ORIGIN[0]) / RES))
def world(r, c): return (ORIGIN[0] + (c + .5) * RES, ORIGIN[1] + (H - 1 - r + .5) * RES)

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
                h = math.hypot(v[0] - g[0], v[1] - g[1])
                heapq.heappush(openq, (ng + h, ng, v))
    if g not in came: return None
    p = []; u = g
    while u is not None: p.append(u); u = came[u]
    return p[::-1]

def length_m(p): return sum(math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(p, p[1:])) * RES

# start = where mapping started (0,0); goal = farthest reachable free cell
start = cell(0.0, 0.0)
if not np.isfinite(cost[start]):
    rr, cc = np.where(np.isfinite(cost)); k = np.argmin((rr-start[0])**2 + (cc-start[1])**2); start = (rr[k], cc[k])
reach = ndi.label(np.isfinite(cost))[0]; same = reach == reach[start]
rr, cc = np.where(same)
if len(sys.argv) == 3:
    goal = cell(float(sys.argv[1]), float(sys.argv[2]))
else:
    d = (rr - start[0])**2 + (cc - start[1])**2; k = np.argmax(d); goal = (rr[k], cc[k])

routes = []; bands = []; work = cost.copy()
for i in range(8):
    if len(routes) == 3: break
    p = astar(work, start, goal)
    if p is None: break
    # skip if almost the same as an earlier route
    band = np.zeros_like(blocked)
    for r, c in p: band[r, c] = True
    band = ndi.binary_dilation(band, iterations=5)          # +-25 cm corridor around the route
    # keep it only if at least 40% of it runs outside every earlier route's corridor
    if all(np.mean([not qb[r, c] for r, c in p]) >= 0.4 for qb in bands):
        routes.append(p); bands.append(band)
    work[band & np.isfinite(work)] += 15.0                  # make it expensive -> next search avoids it
clear = lambda p: float(np.mean(dist[tuple(np.array(p).T)]))
routes.sort(key=length_m)
names = ['Shortest'] + ['Alternative'] * (len(routes) - 1)
if len(routes) > 1:
    k = max(range(len(routes)), key=lambda i: clear(routes[i]))
    if k != 0: names[k] = 'Most space'
print('start', world(*start), 'goal', world(*goal))
for i, p in enumerate(routes):
    print(f'{names[i]}: {length_m(p):.2f} m, average space to obstacles {clear(p):.2f} m')

S = 6
rgb = np.stack([im]*3, -1).astype(np.uint8)
rgb[hard & free] = [255, 210, 210]                          # too close for the robot
img = Image.fromarray(rgb).resize((W*S, H*S), Image.NEAREST); d = ImageDraw.Draw(img)
cols = [(30, 120, 255), (40, 170, 60), (240, 140, 0)]
for i, p in enumerate(routes):
    pts = [((c + .5) * S, (r + .5) * S) for r, c in p]
    d.line(pts, fill=cols[i], width=5)
for (r, c), t, col in [(start, 'START', (0,0,0)), (goal, 'GOAL', (200,0,0))]:
    x, y = (c + .5) * S, (r + .5) * S
    d.ellipse([x-9, y-9, x+9, y+9], fill=col); d.text((x+12, y-8), t, fill=col)
pad = 30 + 18 * len(routes)
canvas = Image.new('RGB', (img.width, img.height + pad), 'white'); canvas.paste(img, (0, pad)); dc = ImageDraw.Draw(canvas)
dc.text((8, 6), 'Route options on my room map (pink = too close to walls for the robot)', fill='black')
for i, p in enumerate(routes):
    dc.text((8, 24 + 18*i), f'{names[i]}: {length_m(p):.2f} m long, average space to obstacles {clear(p):.2f} m', fill=cols[i])
canvas.save('routes.png')
