# -*- coding: utf-8 -*-
"""Chọn 12 góc hình bù (fill) -> bu.json.
  python chon_bu.py [thư-mục-out]
Cách chọn: đi dọc đường máy (khung ngang và khung dọc, lệch thêm 15 cm quanh đường), tìm những mảng bề mặt máy nhìn thấy mà hai mốc hai bên
lẫn mốc kế đó đều không thấy (khuất sau vật khác, ngoài khung). Mỗi mảng nặng nhẹ theo diện tích nó chiếm trên màn hình.
Rồi thử vài trăm chỗ đặt máy góc ngang 88 độ, mỗi lượt lấy chỗ vá được nhiều nhất phần còn thiếu."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy                                                             # cần cho mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import duong_may as DM
from kiem_duong import pchip_catmull

DAY = os.path.dirname(os.path.abspath(__file__))
ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DAY, '..', 'out')
SO = 12
t0 = time.time()
rs = np.random.RandomState(7)


def doc():
    S = json.load(open(os.path.join(ra, 'scene.json')))
    B = np.fromfile(os.path.join(ra, 'mesh.bin'), np.uint8)
    V, T, K, n = [], [], [], 0
    N = [d for d in S['nodes'] if d['kind'] != 'glass']
    for k, d in enumerate(N):
        m = S['meshes'][d['mesh']]
        q = B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3) / 65535.
        c = 2 if m['indexType'] == 'u16' else 4
        t = B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64)
        lo, hi = np.array(m['min']), np.array(m['max'])
        M = np.array(d['matrix']).reshape(4, 4).T
        V.append((lo + q * (hi - lo)) @ M[:3, :3].T + M[:3, 3])
        T.append(t + n)
        K.append(np.full(len(t), k))
        n += len(q)
    return np.vstack(V), np.vstack(T), np.concatenate(K), [d['name'] for d in N]


V, T, K, N = doc()
cay = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
# rải điểm theo diện tích, đồ vật dày điểm hơn tường sàn
A = V[T]
no = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
s = np.linalg.norm(no, axis=1) / 2
nen = np.isin(K, [k for k, n in enumerate(N) if n.startswith(('tuong', 'san', 'tran'))])
P, NO, DT, KP = [], [], [], []
for q, so in ((nen, 9000), (~nen, 15000)):
    i = np.nonzero(q)[0]
    j = rs.choice(i, so, p=s[i] / s[i].sum())
    u, w = np.sqrt(rs.rand(so, 1)), rs.rand(so, 1)
    P.append(A[j, 0] * (1 - u) + A[j, 1] * u * (1 - w) + A[j, 2] * u * w)
    NO.append(no[j] / (2 * s[j, None] + 1e-12))
    DT.append(np.full(so, s[i].sum() / so))
    KP.append(K[j])
P, NO, DT, KP = np.vstack(P), np.vstack(NO), np.concatenate(DT), np.concatenate(KP)


def thay(e, l, fov, ti):
    """Điểm nào máy này nhìn thấy, và mật độ điểm ảnh ở đó (diện tích chiếu trên một mét vuông bề mặt, tính theo khung rộng 1)."""
    e = np.array(e, float)
    f = np.array(l, float) - e
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = P - e
    x, y, z = d @ r, d @ u, d @ f
    k = np.tan(np.radians(fov / 2))
    L = np.linalg.norm(d, axis=1)
    c = np.abs((d * NO).sum(1)) / L
    ok = (z > .05) & (np.abs(x) < z * k * .985) & (np.abs(y) < z * k / ti * .985) & (c > .03)
    v = Vector(e)
    for i in np.nonzero(ok)[0]:
        h = cay.ray_cast(v, Vector(d[i] / L[i]))
        if h[0] is not None and h[3] < L[i] - .006:
            ok[i] = False
    return ok, np.where(ok, c / np.maximum(z, .05) ** 2 / (2 * k) ** 2 * ti, 0)


can = np.zeros(len(P))                                                 # điểm trên màn hình còn thiếu, cộng qua mọi chỗ đứng
dac = np.zeros(len(P))                                                 # mật độ đường máy cần ở điểm đó
tong = 0.
for bo, moc, ti in (('d', DM.D, 1.6), ('m', DM.M, 9 / 16)):
    TM = [thay(e, l, DM.FOV[bo], ti) for e, l in moc]
    for i in range(11):
        gan = [i, i + 1] + ([i + 2] if i < 10 else [i - 1])
        phu = np.any([TM[g][0] for g in gan], 0)
        for a in (.25, .5, .75):
            p = DM.P[i] + (DM.P[i + 1] - DM.P[i]) * a
            e = pchip_catmull(DM.P, [m[0] for m in moc], np.array([p]))[0]
            l = pchip_catmull(DM.P, [m[1] for m in moc], np.array([p]))[0]
            for lech in (np.zeros(3), rs.uniform(-1, 1, 3) * [.15, .15, .08]):
                ok, md = thay(e + lech, l + lech * .3, DM.FOV[bo], ti)
                w = md * DT
                tong += w.sum()
                can += w * ~phu
                dac = np.maximum(dac, md)
print(f'thiếu {100 * can.sum() / tong:.2f}% diện tích màn hình dọc đường máy; {time.time() - t0:.0f}s', flush=True)
for k in np.argsort(-np.bincount(KP, can, len(N)))[:10]:
    print('   %-14s %.2f%%' % (N[k], 100 * can[KP == k].sum() / tong))

# chỗ đặt máy thử: tay chọn những góc khuất đề bài nêu, cộng chỗ ngẫu nhiên quanh các mảng thiếu
THU = [((-1.9, 3.62, 1.5), (1.2, 3.55, .4)), ((2.3, 3.62, 1.35), (.2, 3.5, .5)), ((4.45, -.55, 1.25), (2.9, 1.2, .35)), ((4.55, 1.45, .55), (3.2, 3.1, .45)), ((2.45, 2.0, .42), (4.3, 3.0, .35)),
       ((-3.0, -.2, 1.9), (-2.7, 2.2, 0.)), ((.4, -2.6, 2.1), (.6, -.6, 0.)), ((2.3, -1.6, 2.0), (3.0, .3, 0.)), ((.2, .2, 1.9), (.25, 2.0, .1)), ((1.9, 2.6, 1.9), (2.6, 1.2, 0.))]
EP = [THU[0], THU[2], THU[4]]
nang = np.nonzero(can > 0)[0]
for _ in range(900):
    i = nang[rs.choice(len(nang), p=can[nang] / can[nang].sum())]
    n = NO[i]
    h = rs.normal(size=3)
    h /= np.linalg.norm(h)
    g = cay.ray_cast(Vector(P[i] + n * .02), Vector(n))
    g2 = cay.ray_cast(Vector(P[i] - n * .02), Vector(-n))
    if (g2[3] or 9) > (g[3] or 9):                                       # quay về phía thoáng hơn
        n = -n
    h = h + 1.3 * n
    h /= np.linalg.norm(h)
    e = P[i] + h * rs.uniform(.6, 2.6)
    if not (-4.7 < e[0] < 4.7 and -7.6 < e[1] < 3.8 and .2 < e[2] < 2.7):
        continue
    THU.append((tuple(e.round(3)), tuple((P[i] + rs.normal(size=3) * .2).round(3))))
UV = []
for e, l in THU:
    if np.linalg.norm(np.array(l) - e) < .2 or abs(l[0] - e[0]) + abs(l[1] - e[1]) < .05 or cay.find_nearest(e)[3] < .14:
        continue
    ok, md = thay(e, l, 88., 4 / 3)
    UV.append((e, l, ok, np.minimum(1, md * 1280 / (dac * 1900 + 1e-9) * 2.2) * (md > 0)))       # nét kém hơn đường máy cần thì tính ít điểm
print(f'{len(UV)} chỗ thử, {time.time() - t0:.0f}s', flush=True)
con, chon = can.copy(), []
for lan in range(SO):
    diem = [float((con * q[3]).sum()) for q in UV]
    j = int(np.argmax(diem))
    if lan < len(EP):                                                    # ba chỗ đề bài gọi tên: sau phông, sau xe, gầm bàn
        j = next(k for k, q in enumerate(UV) if tuple(q[0]) == EP[lan][0])
    e, l, ok, q = UV.pop(j)
    chon.append(dict(eye=[float(x) for x in e], look=[float(x) for x in l]))
    con = con * (1 - q)
    vat = np.bincount(KP, can * q, len(N))
    print(f'fill-{len(chon) - 1:02d} mắt {e} nhìn {l}: vá {100 * diem[j] / tong:.3f}%, còn {100 * con.sum() / tong:.3f}% | ' + ', '.join(N[k] for k in np.argsort(-vat)[:4]), flush=True)
json.dump(chon, open(os.path.join(DAY, 'bu.json') + '.tam', 'w'), indent=0)
os.replace(os.path.join(DAY, 'bu.json') + '.tam', os.path.join(DAY, 'bu.json'))
print(f'xong {time.time() - t0:.0f}s')
