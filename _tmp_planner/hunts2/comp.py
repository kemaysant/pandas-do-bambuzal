"""Componentes andáveis de uma grade grande e quais spawns caem em cada uma."""
import sys, collections
import xml.etree.ElementTree as ET
from collections import deque

grade, X0, Y0, Z, spawnxml = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
L = open(grade).read().split('\n')
L = [l for l in L if l]
H, W = len(L), len(L[0])
comp = [[-1] * W for _ in range(H)]
cs = []
for y in range(H):
    for x in range(W):
        if L[y][x] != '0' and comp[y][x] < 0:
            k = len(cs); q = deque([(x, y)]); comp[y][x] = k; cells = []
            while q:
                a, b = q.popleft(); cells.append((a, b))
                for da in (-1, 0, 1):
                    for db in (-1, 0, 1):
                        u, v = a + da, b + db
                        if 0 <= u < W and 0 <= v < H and L[v][u] != '0' and comp[v][u] < 0:
                            comp[v][u] = k; q.append((u, v))
            cs.append(cells)
sp = collections.defaultdict(collections.Counter)
for s in ET.parse(spawnxml).getroot():
    cx, cy, cz = int(s.get('centerx')), int(s.get('centery')), int(s.get('centerz'))
    for m in s:
        x = cx + int(m.get('x', 0)) - X0; y = cy + int(m.get('y', 0)) - Y0; z = int(m.get('z', cz))
        if z == Z and 0 <= x < W and 0 <= y < H:
            k = comp[y][x]
            sp[k][m.get('name')] += 1
for k, c in sorted(sp.items(), key=lambda kv: -sum(kv[1].values())):
    if k < 0: print('fora de andável', dict(c)); continue
    cells = cs[k]
    xs = [a for a, b in cells]; ys = [b for a, b in cells]
    st = [(a + X0, b + Y0) for a, b in cells if L[b][a] == '2']
    print('comp %d: %d sqm  x %d..%d  y %d..%d  troca=%s' % (k, len(cells), min(xs) + X0, max(xs) + X0, min(ys) + Y0, max(ys) + Y0, st[:12]))
    print('   ', dict(c))
