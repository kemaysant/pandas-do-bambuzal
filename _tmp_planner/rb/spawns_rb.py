"""Agrupa os spawns das criaturas do Rotten Blood no otservbr-monster.xml do Canary."""
import json, sys, collections
import xml.etree.ElementTree as ET

ARQ = sys.argv[1]
NOMES = {n.lower() for n in [
    'Bloated Man-Maggot', 'Converter', 'Darklight Construct', 'Darklight Emitter', 'Darklight Matter',
    'Darklight Source', 'Darklight Striker', 'Meandering Mushroom', 'Mycobiontic Beetle', 'Oozing Carcass',
    'Oozing Corpus', 'Rotten Man-Maggot', 'Sopping Carcass', 'Sopping Corpus', 'Walking Pillar',
    'Wandering Pillar', 'Elder Bloodjaw', 'Mushroom']}

pts = []
for sp in ET.parse(ARQ).getroot():
    cx, cy, cz = int(sp.get('centerx')), int(sp.get('centery')), int(sp.get('centerz'))
    if not (33700 <= cx <= 34250 and 31550 <= cy <= 32100): continue
    for m in sp:
        nome = m.get('name', '')
        x = cx + int(m.get('x', 0)); y = cy + int(m.get('y', 0)); z = int(m.get('z', cz))
        pts.append((x, y, z, nome))

# agrupar por conectividade (distância <= 25 SQM, mesmo andar ou andar vizinho)
n = len(pts); pai = list(range(n))
def f(i):
    while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
    return i
for i in range(n):
    for j in range(i + 1, n):
        a, b = pts[i], pts[j]
        if abs(a[0] - b[0]) <= 25 and abs(a[1] - b[1]) <= 25 and abs(a[2] - b[2]) <= 1:
            pai[f(i)] = f(j)
grupos = collections.defaultdict(list)
for i in range(n): grupos[f(i)].append(pts[i])
for g in sorted(grupos.values(), key=lambda g: (min(p[0] for p in g), min(p[1] for p in g))):
    nomes = collections.Counter(p[3] for p in g)
    rb = sum(c for k, c in nomes.items() if k.lower() in NOMES)
    if rb == 0: continue
    porz = collections.defaultdict(list)
    for p in g: porz[p[2]].append(p)
    print('GRUPO', len(g), dict(nomes))
    for z, ps in sorted(porz.items()):
        print('  z%d x %d..%d y %d..%d  (%d)' % (z, min(p[0] for p in ps), max(p[0] for p in ps),
                                               min(p[1] for p in ps), max(p[1] for p in ps), len(ps)),
              dict(collections.Counter(p[3] for p in ps)))
