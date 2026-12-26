# -*- coding: utf-8 -*-
"""So khối trong out/mesh.bin với khối thật đã đem dựng hình: từ mỗi mốc máy bắn mấy nghìn tia, đo chỗ tia chạm khối thật cách khối xuất bao xa.
  TEX=... python kiem_khoi.py [thư-mục-out]
Kính (kind glass) bỏ ở cả hai bên vì trang không vẽ. Mục tiêu: lệch dưới 4 mm."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import canh, duong_may as DM
from kiem_duong import pchip_catmull

ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
S = json.load(open(os.path.join(ra, 'scene.json')))
B = np.fromfile(os.path.join(ra, 'mesh.bin'), np.uint8)
V, T, n = [], [], 0
for d in S['nodes']:
    if d['kind'] == 'glass':
        continue
    m = S['meshes'][d['mesh']]
    q = B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3) / 65535.
    c = 2 if m['indexType'] == 'u16' else 4
    t = B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64)
    lo, hi = np.array(m['min']), np.array(m['max'])
    M = np.array(d['matrix']).reshape(4, 4).T
    V.append((lo + q * (hi - lo)) @ M[:3, :3].T + M[:3, 3])
    T.append(t + n)
    n += len(q)
XV, XT = V, T
xuat = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(T).tolist(), all_triangles=True)

canh.dung_canh()
V, T, K, n = [], [], [], 0
for o in bpy.data.objects:
    if o.type != 'MESH' or o.get('kind') == 'glass':
        continue
    me = o.data
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    M = np.array(o.matrix_world)
    V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    T.append(t.reshape(-1, 3) + n)
    K += [o.name] * (len(t) // 3)
    n += len(v) // 3
that = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(T).tolist(), all_triangles=True)

KV = np.vstack(XV)[np.vstack(XT)]


def chinh_xac(p):
    """Khoảng cách từ p tới khối xuất, tính số thực kép. BVH của Blender dùng số thực đơn nên sai vài mm với tam giác dài 10 m rộng 1 cm."""
    a, b, c = KV[:, 0], KV[:, 1], KV[:, 2]
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30
    h = ((p - a) * n).sum(1)
    q = p - h[:, None] * n
    trong = np.ones(len(a), bool)
    d = np.full(len(a), 9.)
    for x, y in ((a, b), (b, c), (c, a)):
        trong &= (np.cross(y - x, q - x) * n).sum(1) >= -1e-12
        e = y - x
        t = np.clip(((p - x) * e).sum(1) / ((e * e).sum(1) + 1e-30), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - x - t[:, None] * e, axis=1))
    return float(np.where(trong, np.abs(h), d).min())


rs = np.random.RandomState(4)
moi, vat = [], {}
P = [('d-%02d' % i, *m, DM.FOV['d'], 1.6) for i, m in enumerate(DM.D)] + [('m-%02d' % i, *m, DM.FOV['m'], 9 / 16) for i, m in enumerate(DM.M)]
for ten, e, l, fov, ti in P:
    e, f = np.array(e, float), np.array(l, float) - np.array(e, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = np.tan(np.radians(fov / 2))
    X, Y = rs.uniform(-k, k, 2500), rs.uniform(-k / ti, k / ti, 2500)
    G, sau = [], []
    for x, y in zip(X, Y):
        h = f + x * r + y * u
        h /= np.linalg.norm(h)
        a = that.ray_cast(Vector(e), Vector(h))
        if a[0] is None:
            continue
        g = xuat.find_nearest(a[0])[3]
        if g > .0015:
            g = min(g, chinh_xac(np.array(a[0])))
        b = xuat.ray_cast(Vector(e), Vector(h))
        G.append(g)
        sau.append(abs(b[3] - a[3]) if b[0] is not None else 99)
        w = vat.setdefault(K[a[2]], [])
        w.append(g)
    G, sau = np.array(G) * 1000, np.array(sau) * 1000
    moi.append(G)
    print(f'{ten}: {len(G)} tia, cách khối xuất: giữa {np.median(G):.2f} mm, 99% dưới {np.percentile(G, 99):.2f}, xa nhất {G.max():.2f} mm | lệch sâu theo tia quá 4 mm: {(sau > 4).mean() * 100:.2f}% (mép vật)', flush=True)
G = np.concatenate(moi)
print(f'TỔNG {len(G)} tia: giữa {np.median(G):.2f} mm, 99,9% dưới {np.percentile(G, 99.9):.2f} mm, xa nhất {G.max():.2f} mm, quá 4 mm {(G > 4).sum()} tia')
xa = sorted(((max(w) * 1000, k) for k, w in vat.items()), reverse=True)[:12]
print('vật lệch nhiều nhất:', ', '.join(f'{k} {d:.2f}' for d, k in xa))
print('KHỐI KHỚP' if (G > 4).mean() < 2e-4 else 'XEM LẠI')
