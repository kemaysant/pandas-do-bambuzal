"""Acha os spawns de criaturas-chave no otservbr-monster.xml e mostra todas as criaturas da região."""
import sys, collections
import xml.etree.ElementTree as ET

ARQ = sys.argv[1]
CHAVE = [n.lower() for n in sys.argv[2].split(',')]
pts = []
for sp in ET.parse(ARQ).getroot():
    cx, cy, cz = int(sp.get('centerx')), int(sp.get('centery')), int(sp.get('centerz'))
    for m in sp:
        nome = m.get('name', '')
        pts.append((cx + int(m.get('x', 0)), cy + int(m.get('y', 0)), int(m.get('z', cz)), nome))
ach = [p for p in pts if p[3].lower() in CHAVE]
print('achados', len(ach))
if not ach: sys.exit()
x0, x1 = min(p[0] for p in ach) - 30, max(p[0] for p in ach) + 30
y0, y1 = min(p[1] for p in ach) - 30, max(p[1] for p in ach) + 30
z0, z1 = min(p[2] for p in ach), max(p[2] for p in ach)
print('bbox chave x %d..%d y %d..%d z %d..%d' % (x0 + 30, x1 - 30, y0 + 30, y1 - 30, z0, z1))
reg = [p for p in pts if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 - 1 <= p[2] <= z1 + 1]
porz = collections.defaultdict(list)
for p in reg: porz[p[2]].append(p)
for z, ps in sorted(porz.items()):
    print('z%d x %d..%d y %d..%d (%d)' % (z, min(p[0] for p in ps), max(p[0] for p in ps),
                                         min(p[1] for p in ps), max(p[1] for p in ps), len(ps)),
          dict(collections.Counter(p[3] for p in ps)))
    for nome in sorted(set(p[3] for p in ps)):
        q = [p for p in ps if p[3] == nome]
        print('   %-24s x %d..%d y %d..%d' % (nome, min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)))
