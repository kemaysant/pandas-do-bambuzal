"""Componentes andáveis fechados (sem troca de andar '2') numa grade grande: candidatos a sala de boss.
Uso: rooms.py grade.txt X0 Y0 [min] [max]"""
import sys
from collections import deque
grade, X0, Y0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
mn = int(sys.argv[4]) if len(sys.argv) > 4 else 80
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 3000
L = [l for l in open(grade).read().split('\n') if l]
H, W = len(L), len(L[0])
seen = [[False] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if L[y][x] == '0' or seen[y][x]: continue
        q = deque([(x, y)]); seen[y][x] = True; cells = []
        while q:
            a, b = q.popleft(); cells.append((a, b))
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    u, v = a + da, b + db
                    if 0 <= u < W and 0 <= v < H and not seen[v][u] and L[v][u] != '0':
                        seen[v][u] = True; q.append((u, v))
        n2 = sum(1 for a, b in cells if L[b][a] == '2')
        xs = [a for a, _ in cells]; ys = [b for _, b in cells]
        borda = min(xs) == 0 or min(ys) == 0 or max(xs) == W - 1 or max(ys) == H - 1
        if mn <= len(cells) <= mx:
            print('%5d sqm  x %d..%d  y %d..%d  trocas=%d%s' % (len(cells), min(xs) + X0, max(xs) + X0, min(ys) + Y0,
                                                              max(ys) + Y0, n2, ' (borda)' if borda else ''))
