"""RLE '<c>x<n>' (grade inteira em ordem de linhas, separada por vírgula) + sha256 de T = linhas unidas por '\\n'."""
import hashlib, sys, itertools, collections
for arq in sys.argv[1:]:
    L = [l for l in open(arq).read().split('\n') if l]
    T = '\n'.join(L)
    flat = ''.join(L)
    rle = ','.join('%sx%d' % (c, len(list(g))) for c, g in itertools.groupby(flat))
    # checagem: decodifica e compara
    dec = ''.join(p.split('x')[0] * int(p.split('x')[1]) for p in rle.split(','))
    assert dec == flat
    print('##', arq.split('\\')[-1], '%dx%d' % (len(L[0]), len(L)), 'sha256(T)=' + hashlib.sha256(T.encode()).hexdigest(),
          dict(collections.Counter(flat)))
    print(rle)
