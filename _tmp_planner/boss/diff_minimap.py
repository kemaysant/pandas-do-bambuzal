"""Compara o minimapa explorado do jogador (pasta minimap do cliente, só leitura) com o world.otbm num andar:
lista regiões que o jogador viu e que NÃO existem no otbm (salas que faltam no mapa do Canary).
Uso: diff_minimap.py z"""
import sys, os, re, struct
sys.path.insert(0, r'C:\Users\mikes\Documents\tp-render')
import numpy as np
from PIL import Image
import render_area as R

Z = int(sys.argv[1])
MM = r'C:\Users\mikes\AppData\Local\Tibia\packages\Tibia\minimap'
raw = np.fromfile(R.OTBM_PADRAO, dtype=np.uint8)
fd = np.flatnonzero(raw == R.ESC)
nova = np.ones(len(fd), bool); nova[1:] = np.diff(fd) != 1
inicio = np.maximum.accumulate(np.where(nova, np.arange(len(fd)), 0))
esc = fd[((np.arange(len(fd)) - inicio) % 2) == 0] + 1
marc = np.flatnonzero((raw == R.INI) | (raw == R.FIM)); marc = marc[marc >= 4]
marc = marc[~np.isin(marc, esc)]
passo = np.where(raw[marc] == R.INI, 1, -1); prof = np.cumsum(passo)
ini = marc[(passo == 1) & (prof == 3)]; fim = marc[(passo == -1) & (prof == 2)]
tem = set()
for s, e in zip(ini, fim):
    cab = R._desesc(raw[s + 1:s + 16].tobytes())
    if cab[0] != R.N_AREA: continue
    bx, by, bz = struct.unpack_from('<HHB', cab, 1)
    if bz != Z: continue
    no, _ = R._ler_no(raw[s:e + 1].tobytes(), 0)
    for t in no[2]:
        if t[0] in (R.N_TILE, R.N_CASA): tem.add((bx + t[1][0], by + t[1][1]))
print('tiles no otbm z%d:' % Z, len(tem))
for f in sorted(os.listdir(MM)):
    m = re.match(r'Minimap_Color_(\d+)_(\d+)_(\d+)\.png$', f)
    if not m or int(m.group(3)) != Z: continue
    X0, Y0 = int(m.group(1)), int(m.group(2))
    a = np.asarray(Image.open(os.path.join(MM, f)).convert('RGB'))
    visto = a.sum(axis=2) > 0
    falta = np.zeros_like(visto)
    ys, xs = np.nonzero(visto)
    for y, x in zip(ys, xs):
        if (X0 + x, Y0 + y) not in tem: falta[y, x] = True
    if falta.sum() < 40: continue
    vis = np.zeros_like(falta)
    for y0, x0 in zip(*np.nonzero(falta)):
        if vis[y0, x0]: continue
        q = [(y0, x0)]; vis[y0, x0] = True; cel = []
        while q:
            y, x = q.pop(); cel.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    v, u = y + dy, x + dx
                    if 0 <= v < 256 and 0 <= u < 256 and falta[v, u] and not vis[v, u]:
                        vis[v, u] = True; q.append((v, u))
        if len(cel) >= 40:
            yy = [c[0] for c in cel]; xx = [c[1] for c in cel]
            print('%s: %d px  x %d..%d  y %d..%d' % (f, len(cel), X0 + min(xx), X0 + max(xx), Y0 + min(yy), Y0 + max(yy)))
