"""Sala do Rotrender a partir do minimapa explorado do jogador (pasta minimap do cliente, só leitura).
Gera: recorte, cores por SQM, pontos amarelos (cor de automap 210), grade andável pelo WaypointCost,
PNG ampliado do minimapa (32 px/SQM, sem sprites)."""
import os, hashlib, itertools, collections, json
import numpy as np
from PIL import Image

MM = r'C:\Users\mikes\AppData\Local\Tibia\packages\Tibia\minimap'
OUT = r'C:\Users\mikes\Documents\GitHub\pandas-do-bambuzal\_tmp_planner\boss'
FX, FY, Z = 33792, 32256, 8
cor = np.asarray(Image.open(os.path.join(MM, 'Minimap_Color_%d_%d_%d.png' % (FX, FY, Z))).convert('RGB')).astype(int)
wpc = Image.open(os.path.join(MM, 'Minimap_WaypointCost_%d_%d_%d.png' % (FX, FY, Z)))
print('waypoint mode', wpc.mode)
wp = np.asarray(wpc).astype(int)   # valor cru: 255 = não andável, 254 = não explorado, resto = custo de passo

# componente de pixels vistos que contém o centro aproximado da sala
vis = cor.sum(axis=2) > 0
sx, sy = 33924 - FX, 32336 - FY
seen = np.zeros_like(vis); st = [(sy, sx)]; seen[sy, sx] = True; cel = []
while st:
    y, x = st.pop(); cel.append((y, x))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            v, u = y + dy, x + dx
            if 0 <= v < 256 and 0 <= u < 256 and vis[v, u] and not seen[v, u]:
                seen[v, u] = True; st.append((v, u))
cel = [c for c in cel if wp[c] < 254]          # só o chão andável define o recorte
ys = [c[0] for c in cel]; xs = [c[1] for c in cel]
bx0, bx1, by0, by1 = min(xs) + FX, max(xs) + FX, min(ys) + FY, max(ys) + FY
print('sala vista: x %d..%d y %d..%d (%d px)' % (bx0, bx1, by0, by1, len(cel)))
M = 3
x0, y0 = bx0 - M, by0 - M
w, h = bx1 - bx0 + 1 + 2 * M, by1 - by0 + 1 + 2 * M
sub = cor[y0 - FY:y0 - FY + h, x0 - FX:x0 - FX + w]
subw = wp[y0 - FY:y0 - FY + h, x0 - FX:x0 - FX + w]
cores = collections.Counter(tuple(c) for c in sub.reshape(-1, 3))
print('cores', cores.most_common())
print('waypoint valores', collections.Counter(subw.reshape(-1).tolist()).most_common(12))
amarelos = [(x0 + x, y0 + y) for y in range(h) for x in range(w) if tuple(sub[y, x]) == (255, 255, 0)]
print('amarelos', amarelos)
outros = {c: [(x0 + x, y0 + y) for y in range(h) for x in range(w) if tuple(sub[y, x]) == c]
          for c in cores if c not in ((0, 0, 0), (255, 255, 0)) and cores[c] < 20}
print('cores raras', outros)
# grade: andável = visto e waypoint < 255; '2' = amarelo (cor 210 = troca de andar/teleporte para o cliente)
lin = []
for y in range(h):
    s = ''
    for x in range(w):
        if sub[y, x].sum() > 0 and subw[y, x] < 254: s += '1'
        else: s += '0'
    lin.append(s)
T = '\n'.join(lin)
open(os.path.join(OUT, 'rotrender-room-walk.txt'), 'w', newline='\n').write(T + '\n')
flat = ''.join(lin)
rle = ','.join('%sx%d' % (c, len(list(g))) for c, g in itertools.groupby(flat))
assert ''.join(p.split('x')[0] * int(p.split('x')[1]) for p in rle.split(',')) == flat
print('recorte', x0, y0, w, h, 'sha256(T)', hashlib.sha256(T.encode()).hexdigest(), collections.Counter(flat))
open(os.path.join(OUT, 'rotrender-room-rle.txt'), 'w').write(rle)
Image.fromarray(sub.astype(np.uint8), 'RGB').resize((w * 32, h * 32), Image.NEAREST).save(
    os.path.join(OUT, 'rotrender-room-minimap-32.png'))
print('\n'.join(lin))
