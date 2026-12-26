# -*- coding: utf-8 -*-
"""So khối trong out/mesh.bin với khối thật trong cảnh Blender: bắn tia từ máy qua điểm ảnh ngẫu nhiên, so độ sâu.
  python kiem_khoi.py [thư-mục-out]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import canh
ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
sys.path.insert(0, ra)
import check

canh.dung_canh(sang=False)
for o in list(bpy.data.objects):                       # chỉ giữ vật có xuất khối
    if o.type != 'MESH' or not o.get('xuat'):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
dg, sc = bpy.context.evaluated_depsgraph_get(), bpy.context.scene
check.O = ra
V, T, K, N = check.doc_khoi()
rs = np.random.RandomState(2)
xau = 0
for x in [2. * k + .4 for k in range(8)] + [-1.6, 15.8]:
    w, h = 1024, 1152
    m = check.May((x, -2.3, 1.45), (x, 0, 1.45), 46, w, h)
    iz, tri = check.to_sau(V, T, m)
    st = np.array(['station' in d for d in N])
    vat = np.argwhere((tri >= 0) & st[K[np.maximum(tri, 0)]])
    P = np.vstack([vat[rs.choice(len(vat), min(len(vat), 2600), replace=False)] if len(vat) else np.zeros((0, 2), int), np.stack([rs.randint(0, h, 700), rs.randint(0, w, 700)], 1)])
    d = []
    for j, i in P:
        r = m.f + (i + .5 - w / 2) / m.F * m.r - (j + .5 - h / 2) / m.F * m.u
        n = np.linalg.norm(r)
        ok, q, *_ = sc.ray_cast(dg, Vector(m.e), Vector(r / n))
        d.append((np.array(q) - m.e) @ m.f if ok else np.inf)
    s = np.abs(np.array(d) - 1 / np.maximum(iz[P[:, 0], P[:, 1]], 1e-9)) * 1000
    le = (s > 2).mean() * 100
    xau += le > 1.5
    print(f'x={x:5.1f}: {len(P)} tia, lệch sâu giữa {np.median(s):.3f} mm, 99% dưới {np.percentile(s, 99):.2f} mm, lệch quá 2 mm {le:.2f}% (chỉ ở mép)', flush=True)
print('KHỐI KHỚP' if not xau else 'XEM LẠI')
