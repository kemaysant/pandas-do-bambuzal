import base64, json, re, sys
K = [90, 60, 145, 126, 195, 45]

def dec(tok):
    a = base64.b64decode(tok)
    assert a[0] == 1
    r = bytes(a[i] ^ K[(i - 1) % 6] for i in range(1, len(a)))
    out, i = [], 0
    while i < len(r):
        v, m = 0, 1
        while True:
            b = r[i]; i += 1
            v += (b % 128) * m
            if b < 128: break
            m *= 128
        out.append(v // 2 if v % 2 == 0 else -(v + 1) // 2)
    return out

h = open(sys.argv[1], encoding='utf-8').read().replace('\\"', '"')
mp = h[h.index('"mapPath"'):]
print('cords', dec(re.search(r'"cords":"([^"]+)"', mp).group(1)))
mk = mp[:mp.index('"paths"')]
for icon, pos in re.findall(r'"icon":"(\w+)","isDeleted":false,"_pos":"([^"]+)"', mk):
    print('marker', icon, dec(pos))
for fl, rt in re.findall(r'"floor":(\d+),[^{}]*?"_routes":"([^"]+)"', mp):
    e = dec(rt); x = y = 0; pts = []
    for j in range(0, len(e), 2):
        x += e[j]; y += e[j + 1]; pts.append((x, y))
    print('path floor', fl, pts)
