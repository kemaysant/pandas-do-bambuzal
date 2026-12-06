"""Acha no world.otbm todos os tiles que têm algum dos item ids dados (todas as áreas, todos os andares).
Uso: find_ids.py id1,id2,..."""
import sys, struct, collections
sys.path.insert(0, r'C:\Users\mikes\Documents\tp-render')
import numpy as np
import render_area as R

ids = [int(v) for v in sys.argv[1].split(',')]
raw = np.fromfile(R.OTBM_PADRAO, dtype=np.uint8)
b = raw.tobytes()
# candidatos: FE 06 lo hi (itens dentro de tiles); o id pode ter escape, mas para esses ids não tem FD/FE/FF
cand = set()
for i in ids:
    pat = bytes([0xFE, 0x06, i & 255, i >> 8])
    s = 0
    while True:
        k = b.find(pat, s)
        if k < 0: break
        cand.add(k); s = k + 1
print('candidatos brutos', len(cand))
# acha as áreas (mesma lógica do ler_area) e lê só as que contêm candidatos
fd = np.flatnonzero(raw == R.ESC)
nova = np.ones(len(fd), bool); nova[1:] = np.diff(fd) != 1
inicio = np.maximum.accumulate(np.where(nova, np.arange(len(fd)), 0))
esc = fd[((np.arange(len(fd)) - inicio) % 2) == 0] + 1
marc = np.flatnonzero((raw == R.INI) | (raw == R.FIM)); marc = marc[marc >= 4]
marc = marc[~np.isin(marc, esc)]
passo = np.where(raw[marc] == R.INI, 1, -1); prof = np.cumsum(passo)
ini = marc[(passo == 1) & (prof == 3)]; fim = marc[(passo == -1) & (prof == 2)]
achados = collections.defaultdict(list)
for s, e in zip(ini, fim):
    if not any(s <= c <= e for c in cand): continue
    cab = R._desesc(raw[s + 1:s + 16].tobytes())
    if cab[0] != R.N_AREA: continue
    bx, by, bz = struct.unpack_from('<HHB', cab, 1)
    no, _ = R._ler_no(raw[s:e + 1].tobytes(), 0)
    for t in no[2]:
        if t[0] not in (R.N_TILE, R.N_CASA): continue
        x, y = bx + t[1][0], by + t[1][1]
        for iid in R._itens_do_no(t):
            if iid in ids: achados[iid].append((x, y, bz))
for iid, ps in achados.items():
    print(iid, len(ps), 'x %d..%d y %d..%d z %s' % (min(p[0] for p in ps), max(p[0] for p in ps), min(p[1] for p in ps),
                                                     max(p[1] for p in ps), sorted({p[2] for p in ps})))
    print('  ', sorted(ps))
