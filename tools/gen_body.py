"""Generate a stylised human figure with morph targets (heavy, lean, soft, fit)
from signed distance fields. One topology per sex; each target is the base surface
projected onto that body type's SDF along the base normals.

Output: ../site/js/body-<m|f>.js  ->  window.LORDS_BODY_<M|F> = {meta, b64}
Run:    pip install numpy scipy scikit-image
        python3 tools/gen_body.py 0.017
"""
import json, base64, sys, os
import numpy as np
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix

# ---------------- SDF primitives (vectorised, P: (N,3)) ----------------
def ellipsoid(P, c, r):
    c = np.asarray(c, float); r = np.asarray(r, float)
    k0 = np.linalg.norm((P - c) / r, axis=1)
    k1 = np.linalg.norm((P - c) / (r * r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)

def roundcone(P, a, b, r1, r2):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a; l2 = ba @ ba; rr = r1 - r2
    a2 = l2 - rr * rr; il2 = 1.0 / l2
    pa = P - a; y = pa @ ba; z = y - l2
    xv = pa * l2 - np.outer(y, ba)
    x2 = np.einsum('ij,ij->i', xv, xv); y2 = y * y * l2; z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    out = np.empty(len(P))
    m1 = np.sign(z) * a2 * z2 > k
    m2 = (~m1) & (np.sign(y) * a2 * y2 < k)
    m3 = ~(m1 | m2)
    out[m1] = np.sqrt(x2[m1] + z2[m1]) * il2 - r2
    out[m2] = np.sqrt(x2[m2] + y2[m2]) * il2 - r1
    out[m3] = (np.sqrt(x2[m3] * a2 * il2) + y[m3] * rr) * il2 - r1
    return out

def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25

def mirror(P):
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q

def lerp(a, b, t):
    return tuple(np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t)

# ---------------- body types ----------------
# Girths measured on the SDF (work/measure.py), figure ~1.75 m tall:
#   male   fit   waist ~79 cm, hip ~97 cm   (was 64 cm: read as pinched)
#          lean  waist ~66 cm               heavy ~128 cm   soft ~95 cm
#   female fit   waist ~67 cm, hip ~95 cm   (was 56 cm)
#          lean  waist ~59 cm               heavy ~114 cm   soft ~82 cm
# "Fit" means a healthy waist with muscle added, not a smaller waist than average.
BASE_M = dict(
    sh=0.19, trap=1.0, neck=0.0, cheek=0.0,
    chestW=0.148, chestD=0.098, lat=1.0,
    waistW=0.122, waistD=0.088,
    belly=(0.105, 0.11, 0.08), bellyZ=0.016, bellyY=1.075,
    lh=0.0, hipW=0.146, hipD=0.098, glute=1.0,
    pec=0.55, pecY=1.345, abs=0.0,
    delt=1.0, bic=0.7, armR=0.0, foreR=0.0,
    thighR=0.0, quad=0.7, calf=0.8, calfR=0.0,
    breast=0.0, hair=0.0,
)
def mk(base, **kw):
    d = dict(base); d.update(kw); return d

M_TYPES = {
    'base': BASE_M,
    'fit': mk(BASE_M, sh=0.2, chestW=0.158, chestD=0.106, lat=1.4, waistW=0.145, waistD=0.094,
              belly=(0.124, 0.105, 0.082), bellyZ=0.01, hipW=0.15, delt=1.6, pec=1.15,
              abs=0.7, bic=1.5, armR=0.011, foreR=0.007, quad=1.25, calf=1.15, neck=0.01,
              trap=1.5, glute=1.08, thighR=0.011),
    'heavy': mk(BASE_M, chestW=0.17, chestD=0.13, lat=1.1, waistW=0.198, waistD=0.15,
                belly=(0.19, 0.17, 0.168), bellyZ=0.075, bellyY=1.055, lh=1.35,
                hipW=0.19, hipD=0.125, glute=1.35, delt=1.1, pec=1.3, pecY=1.322,
                bic=0.55, armR=0.019, foreR=0.01, thighR=0.024, quad=0.65, calf=0.9,
                calfR=0.012, neck=0.022, trap=1.25, cheek=0.014, bk=0.1),
    'lean': mk(BASE_M, sh=0.178, chestW=0.126, chestD=0.084, lat=0.6, waistW=0.118, waistD=0.08,
               belly=(0.09, 0.09, 0.06), bellyZ=-0.004, hipW=0.134, hipD=0.088,
               glute=0.7, delt=0.45, pec=0.1, bic=0.2, armR=-0.015, foreR=-0.009,
               thighR=-0.026, quad=0.2, calf=0.4, calfR=-0.012, neck=-0.014, trap=0.5),
    'soft': mk(BASE_M, chestW=0.148, chestD=0.104, lat=0.9, waistW=0.152, waistD=0.12,
               belly=(0.148, 0.138, 0.125), bellyZ=0.045, lh=0.75, hipW=0.165,
               glute=1.12, delt=0.8, pec=0.9, pecY=1.325, bic=0.45, armR=-0.002,
               thighR=0.005, quad=0.5, calf=0.7, trap=0.85, cheek=0.005),
}

BASE_F = mk(BASE_M, sh=0.168, trap=0.7, neck=-0.011, chestW=0.13, chestD=0.092, lat=0.7,
            waistW=0.104, waistD=0.08, belly=(0.098, 0.105, 0.075), bellyZ=0.012,
            hipW=0.17, hipD=0.105, glute=1.25, pec=0.0, delt=0.72, bic=0.4,
            armR=-0.008, foreR=-0.005, thighR=0.008, quad=0.5, calf=0.75,
            breast=1.0, hair=1.0)
F_TYPES = {
    'base': BASE_F,
    'fit': mk(BASE_F, sh=0.172, chestW=0.136, lat=0.95, waistW=0.124, waistD=0.088,
              belly=(0.104, 0.1, 0.076), bellyZ=0.008, hipW=0.174, glute=1.42, delt=1.0,
              bic=0.75, armR=-0.004, quad=1.0, calf=1.0, trap=0.85, breast=0.95,
              abs=0.35, thighR=0.008),
    'heavy': mk(BASE_F, chestW=0.158, chestD=0.125, waistW=0.18, waistD=0.145,
                belly=(0.178, 0.165, 0.16), bellyZ=0.068, bellyY=1.045, lh=1.3,
                hipW=0.212, hipD=0.132, glute=1.6, delt=0.95, bic=0.45, armR=0.016,
                foreR=0.007, thighR=0.032, quad=0.55, calf=0.9, calfR=0.013, neck=0.01,
                trap=1.0, cheek=0.014, breast=1.4, bk=0.1),
    'lean': mk(BASE_F, sh=0.16, chestW=0.116, chestD=0.08, lat=0.5, waistW=0.108,
               waistD=0.074, belly=(0.082, 0.085, 0.058), bellyZ=-0.004, hipW=0.15,
               hipD=0.09, glute=0.82, delt=0.45, bic=0.18, armR=-0.018, foreR=-0.01,
               thighR=-0.024, quad=0.2, calf=0.45, calfR=-0.011, neck=-0.018, trap=0.45,
               breast=0.68),
    'soft': mk(BASE_F, chestW=0.136, waistW=0.134, waistD=0.108, belly=(0.135, 0.128, 0.112),
               bellyZ=0.04, lh=0.7, hipW=0.186, glute=1.35, delt=0.62, bic=0.32,
               armR=-0.004, thighR=0.016, quad=0.42, calf=0.7, breast=1.08, cheek=0.005),
}

# skeleton landmarks (male, metres, y up, z forward)
SHO_Y = 1.415
ELBOW = (0.30, 1.152, -0.022)
WRIST = (0.352, 0.905, 0.02)
HAND = (0.366, 0.835, 0.026)
HIP = (0.088, 0.94, 0.0)
KNEE = (0.105, 0.505, 0.01)
ANKLE = (0.11, 0.09, -0.012)


def body_sdf(P, p, female=False):
    s = 0.955 if female else 1.0
    P = P / s
    Q = mirror(P)

    # ---- head
    cran = ellipsoid(P, (0, 1.65, -0.008), (0.076, 0.09, 0.097))
    face = ellipsoid(P, (0, 1.6, 0.026), (0.06 + p['cheek'] * 0.6, 0.074, 0.07))
    chin = ellipsoid(P, (0, 1.55, 0.038), (0.044 + p['cheek'], 0.032 + p['cheek'] * 0.5, 0.042 + p['cheek'] * 0.4))
    head = smin(smin(cran, face, 0.04), chin, 0.035)
    nose = ellipsoid(P, (0, 1.612, 0.094), (0.011, 0.02, 0.017))
    ears = ellipsoid(Q, (0.074, 1.622, -0.006), (0.011, 0.027, 0.018))
    head = smin(smin(head, nose, 0.014), ears, 0.012)
    if p['hair'] > 0:
        cap = ellipsoid(P, (0, 1.664, -0.022), (0.083, 0.098, 0.102))
        bun = ellipsoid(P, (0, 1.705, -0.098), (0.04, 0.038, 0.038))
        head = smin(head, smin(cap, bun, 0.035), 0.012)
    d = head

    # ---- neck + shoulder girdle
    nk = p['neck']
    neck = roundcone(P, (0, 1.43, -0.016), (0, 1.578, -0.006), 0.06 + nk, 0.05 + nk * 0.8)
    d = smin(d, neck, 0.028)
    tp = p['trap']
    trap = ellipsoid(P, (0, 1.458, -0.034), (0.085 + 0.03 * tp, 0.038 + 0.012 * tp, 0.05 + 0.006 * tp))
    sh = p['sh']
    girdle = roundcone(Q, (0.03, 1.452, -0.02), (sh - 0.012, 1.432, -0.012), 0.044 + 0.006 * tp, 0.04)

    # ---- torso
    chest = ellipsoid(P, (0, 1.33, 0.0), (p['chestW'], 0.15, p['chestD']))
    lt = p['lat']
    lats = ellipsoid(Q, (0.092, 1.27, -0.036), (0.062 * lt, 0.125, 0.056))
    waist = ellipsoid(P, (0, 1.115, 0.0), (p['waistW'], 0.12, p['waistD']))
    bw, bh, bd = p['belly']
    belly = ellipsoid(P, (0, p['bellyY'], p['bellyZ']), (bw, bh, bd))
    pelvis = ellipsoid(P, (0, 0.962, -0.012), (p['hipW'], 0.1, p['hipD']))
    torso = smin(chest, lats, 0.05)
    torso = smin(torso, smin(trap, girdle, 0.05), 0.06)
    torso = smin(torso, waist, 0.06)
    torso = smin(torso, belly, p.get('bk', 0.05))
    torso = smin(torso, pelvis, 0.06)
    if p['lh'] > 0:
        L = p['lh']
        lh = ellipsoid(Q, (0.118, 1.012, -0.014), (0.045 * L, 0.06 * L, 0.07 * L))
        torso = smin(torso, lh, p.get('bk', 0.05))
    g = p['glute']
    glute = ellipsoid(Q, (0.066, 0.906, -0.058), (0.071 * g ** 0.5, 0.08 * g ** 0.4, 0.06 * g))
    torso = smin(torso, glute, 0.04)
    if p['pec'] > 0:
        pe = p['pec']
        pec = ellipsoid(Q, (0.066, p['pecY'], 0.048 + 0.013 * pe), (0.068 * (0.72 + 0.28 * pe), 0.047 + 0.006 * pe, 0.027 + 0.017 * pe))
        torso = smin(torso, pec, 0.028)
    if p['abs'] > 0:
        a = p['abs']
        for yy in (1.215, 1.16, 1.105):
            ab = ellipsoid(Q, (0.026, yy, p['waistD'] - 0.006), (0.024, 0.021, 0.012 * a))
            torso = smin(torso, ab, 0.012)
    if p['breast'] > 0:
        b = p['breast']
        br = ellipsoid(Q, (0.07, 1.282, 0.066 + 0.012 * b), (0.058 * b ** 0.5, 0.056 * b ** 0.5, 0.048 * b))
        torso = smin(torso, br, 0.035)
    d = smin(d, torso, 0.035)

    # ---- arms (A-pose)
    elbow = ELBOW if not female else (0.29, ELBOW[1], ELBOW[2])
    wrist = WRIST if not female else (0.34, WRIST[1], WRIST[2])
    hand_c = HAND if not female else (0.353, HAND[1], HAND[2])
    sho = (sh + 0.012, 1.40, -0.012)
    dl = p['delt']
    delt = ellipsoid(Q, (sh, SHO_Y, -0.008), (0.05 + 0.014 * dl, 0.049 + 0.011 * dl, 0.05 + 0.014 * dl))
    ar = p['armR']
    upper = roundcone(Q, sho, elbow, 0.044 + ar, 0.034 + ar * 0.7)
    arm = smin(delt, upper, 0.045)
    bi = p['bic']
    if bi > 0:
        mid = lerp(sho, elbow, 0.45)
        bic = ellipsoid(Q, (mid[0], mid[1], mid[2] + 0.03), (0.03 * bi ** 0.4, 0.068, 0.021 + 0.015 * bi))
        tri = ellipsoid(Q, (mid[0] + 0.004, mid[1] + 0.015, mid[2] - 0.026), (0.031 * bi ** 0.4, 0.075, 0.02 + 0.011 * bi))
        arm = smin(arm, smin(bic, tri, 0.02), 0.03)
    fr = p['foreR']
    fore = roundcone(Q, elbow, wrist, 0.037 + fr, 0.025 + fr * 0.5)
    fm = lerp(elbow, wrist, 0.25)
    forem = ellipsoid(Q, fm, (0.036 + fr, 0.07, 0.036 + fr))
    arm = smin(arm, smin(fore, forem, 0.03), 0.025)
    hand = ellipsoid(Q, hand_c, (0.024, 0.066, 0.04))
    arm = smin(arm, hand, 0.03)
    d = smin(d, arm, 0.04)

    # ---- legs
    tr = p['thighR']
    thigh = roundcone(Q, HIP, KNEE, 0.083 + tr, 0.052 + tr * 0.5)
    qd = p['quad']
    if qd > 0:
        quad = ellipsoid(Q, (0.1, 0.72, 0.036), (0.055 + 0.012 * qd, 0.15, 0.03 + 0.024 * qd))
        thigh = smin(thigh, quad, 0.04)
    knee = ellipsoid(Q, (0.106, 0.505, 0.03), (0.045, 0.05, 0.04))
    cr = p['calfR']
    shin = roundcone(Q, (0.105, 0.5, 0.004), ANKLE, 0.049 + cr, 0.031 + cr * 0.4)
    cf = p['calf']
    calf = ellipsoid(Q, (0.106, 0.38, -0.028), (0.036 + 0.01 * cf + cr, 0.1, 0.03 + 0.016 * cf + cr))
    leg = smin(smin(thigh, knee, 0.04), smin(shin, calf, 0.04), 0.035)
    foot = roundcone(Q, (0.11, 0.05, -0.035), (0.124, 0.028, 0.115), 0.038, 0.028)
    leg = smin(leg, foot, 0.03)
    d = smin(d, leg, 0.03)
    return d * s


def grad(f, P, eps=1e-4):
    g = np.zeros_like(P)
    for i in range(3):
        e = np.zeros(3); e[i] = eps
        g[:, i] = (f(P + e) - f(P - e)) / (2 * eps)
    return g


def adjacency(n, F):
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    E = np.vstack([E, E[:, ::-1]])
    A = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)).tocsr()
    A.data[:] = 1.0
    deg = np.asarray(A.sum(axis=1)).ravel()
    return A, deg


def taubin(V, A, deg, iters=8, lam=0.5, mu=-0.53):
    for _ in range(iters):
        for f_ in (lam, mu):
            V = V + f_ * ((A @ V) / deg[:, None] - V)
    return V


def project_grad(P, f, iters=16, maxstep=0.02):
    for _ in range(iters):
        d = f(P); g = grad(f, P)
        gn = np.maximum((g * g).sum(1), 1e-9)
        step = (d / gn)[:, None] * g
        L = np.linalg.norm(step, axis=1, keepdims=True)
        P = P - step * np.minimum(1.0, maxstep / np.maximum(L, 1e-9))
    return P


def project_normal(P0, N, f, iters=18, maxstep=0.025):
    s = np.zeros(len(P0))
    for _ in range(iters):
        P = P0 + s[:, None] * N
        d = f(P); g = grad(f, P)
        gd = (g * N).sum(1)
        gd = np.where(np.abs(gd) < 0.25, np.where(gd >= 0, 0.25, -0.25), gd)
        st = np.clip(d / gd, -maxstep, maxstep)
        s = s - st
    return P0 + s[:, None] * N


def build(types, female, voxel):
    fb = lambda P: body_sdf(P, types['base'], female)
    x0, x1, y0, y1, z0, z1 = -0.46, 0.46, -0.02, 1.8, -0.24, 0.34
    xs = np.arange(x0, x1, voxel); ys = np.arange(y0, y1, voxel); zs = np.arange(z0, z1, voxel)
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    vol = fb(G).reshape(len(xs), len(ys), len(zs))
    V, F, _, _ = marching_cubes(vol, 0.0, spacing=(voxel, voxel, voxel))
    V = V + np.array([x0, y0, z0])
    F = F.copy()
    A, deg = adjacency(len(V), F)
    V = taubin(V, A, deg)
    V = project_grad(V, fb)
    g = grad(fb, V); N = g / np.linalg.norm(g, axis=1, keepdims=True)
    targets = {}
    for name in ('heavy', 'lean', 'soft', 'fit'):
        ft = (lambda t: (lambda P: body_sdf(P, types[t], female)))(name)
        T = project_normal(V, N, ft)
        D = T - V
        nbad0 = int((np.abs(ft(T)) > 0.002).sum())
        # smooth the whole displacement field (removes folds), then re-snap gently
        for _ in range(3):
            for _ in range(10):
                D = 0.5 * D + 0.5 * (A @ D) / deg[:, None]
            T = project_grad(V + D, ft, iters=8, maxstep=0.006)
            D = T - V
        err = np.abs(ft(V + D))
        print(f'  {name}: initially bad {nbad0}  max|sdf|={err.max():.4f}  >2mm={(err > 0.002).sum()}  maxdelta={np.abs(D).max():.3f}')
        targets[name] = D
    return V, F, targets


def pack(V, F, targets):
    lo = V.min(0); hi = V.max(0)
    scale = (hi - lo) / 65534.0
    q = np.round((V - lo) / scale - 32767).astype(np.int16)
    names = list(targets); dsc = []; parts = [q.tobytes()]
    for n in names:
        D = targets[n]; m = max(np.abs(D).max(), 1e-6) / 127.0
        dsc.append(float(m))
        parts.append(np.clip(np.round(D / m), -127, 127).astype(np.int8).tobytes())
    idx = F.astype(np.uint16 if len(V) < 65536 else np.uint32)
    pad = (-sum(len(x) for x in parts)) % 4
    parts.append(b'\0' * pad); parts.append(idx.tobytes())
    blob = b''.join(parts)
    meta = dict(nv=int(len(V)), ni=int(F.size), lo=[round(x, 6) for x in lo.tolist()],
                scale=[float('%.8g' % x) for x in scale.tolist()], targets=names,
                dscale=[float('%.6g' % x) for x in dsc], pad=pad, idx32=bool(len(V) >= 65536))
    return meta, base64.b64encode(blob).decode()


if __name__ == '__main__':
    voxel = float(sys.argv[1]) if len(sys.argv) > 1 else 0.015
    for sex, types, female in (('M', M_TYPES, False), ('F', F_TYPES, True)):
        print(sex)
        V, F, T = build(types, female, voxel)
        meta, b64 = pack(V, F, T)
        print(f'  verts={meta["nv"]} tris={meta["ni"] // 3} b64={len(b64) / 1024:.0f}KB')
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'js', f'body-{sex.lower()}.js')
        with open(out, 'w') as fh:
            fh.write(f'/* generated by gen_body.py */window.LORDS_BODY_{sex}={{meta:{json.dumps(meta)},b64:"{b64}"}};\n')
