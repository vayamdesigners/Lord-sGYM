import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import gen_body as G
from skimage.measure import find_contours

def slice_metrics(p, female, y, res=0.002):
    xs = np.arange(-0.45, 0.45, res); zs = np.arange(-0.3, 0.35, res)
    X, Z = np.meshgrid(xs, zs, indexing='ij')
    P = np.stack([X.ravel(), np.full(X.size, y), Z.ravel()], 1)
    d = G.body_sdf(P, p, female).reshape(X.shape)
    best = None
    for c in find_contours(d, 0.0):
        cx = xs[0] + c[:, 0] * res; cz = zs[0] + c[:, 1] * res
        if cx.min() < 0 < cx.max() and cz.min() < 0 < cz.max():
            per = np.sum(np.hypot(np.diff(cx), np.diff(cz)))
            if best is None or per > best[0]:
                best = (per, cx.max() - cx.min(), cz.max(), cz.min())
    return best  # perimeter, width, zfront, zback

def report(types, female, label):
    s = 0.955 if female else 1.0
    print(label)
    levels = {'chest': 1.30, 'underbust': 1.22, 'waist': 1.12, 'navel': 1.06, 'hip': 0.93}
    for name in ('base', 'fit', 'heavy', 'soft', 'lean'):
        row = []
        for k, y in levels.items():
            m = slice_metrics(types[name], female, y * s)
            row.append(f'{k}:{m[0]*100:5.1f}cm w{m[1]*100:4.1f} zf{m[2]*100:4.1f}')
        print(f'  {name:6s}', ' | '.join(row))

if __name__ == '__main__':
    report(G.M_TYPES, False, 'MALE'); report(G.F_TYPES, True, 'FEMALE')
