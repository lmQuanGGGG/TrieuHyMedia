# -*- coding: utf-8 -*-
"""So khối trong out/mesh.bin với khối thật trong cảnh Blender: bắn tia từ máy qua điểm ảnh ngẫu nhiên, so khoảng cách vuông góc với mặt.
Cảnh thật là đúng thứ Cycles nhìn thấy (gạch từng viên, sàn từng thanh); khối xuất là mặt phẳng thay thế và lưới đã giản lược.
  python kiem_khoi.py [thư-mục-out]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import canh, duong_may as DM
ra = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
sys.path.insert(0, ra)
import check

canh.dung_canh(sang=False)
for o in list(bpy.data.objects):                       # bỏ khối thay thế; nét mảnh chỉ có trong hình thì không tính
    if o.type != 'MESH' or o.get('chi_khoi') or o.get('kind') == 'glass' or (not o.get('xuat') and not o.name.startswith(('gach-', 'san'))):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
dg, sc = bpy.context.evaluated_depsgraph_get(), bpy.context.scene
check.O = ra
V, T, K, N = check.doc_khoi()
NT = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
NT /= np.maximum(np.linalg.norm(NT, axis=1), 1e-15)[:, None]
rs = np.random.RandomState(2)
xau = 0
for bo in ('d', 'm'):
    for i in range(DM.so_goc(bo)):
        eye, look, fov = DM.goc_may(bo, i)
        w, h = (960, 600) if bo == 'd' else (540, 960)
        m = check.May(eye, look, fov, w, h)
        iz, tri = check.to_sau(V, T, m)
        P = np.stack([rs.randint(0, h, 3000), rs.randint(0, w, 3000)], 1)
        d, k = [], []
        for j, q in P:
            r = m.f + (q + .5 - w / 2) / m.F * m.r - (j + .5 - h / 2) / m.F * m.u
            n = np.linalg.norm(r)
            ok, c, _, _, ob, _ = sc.ray_cast(dg, Vector(m.e), Vector(r / n))
            d.append((np.array(c) - m.e) @ m.f if ok else np.inf)
            k.append(ob.name if ok else '')
        z = 1 / np.maximum(iz[P[:, 0], P[:, 1]], 1e-9)
        tt = tri[P[:, 0], P[:, 1]]
        R = m.f + ((P[:, 1] + .5 - w / 2) / m.F)[:, None] * m.r - ((P[:, 0] + .5 - h / 2) / m.F)[:, None] * m.u
        s = np.abs((np.array(d) - z) * (R * NT[np.maximum(tt, 0)]).sum(1)) * 1000         # khoảng cách vuông góc với mặt khối, mm
        le = (s > 4).mean() * 100
        xau += le > 1.5
        ten = [N[K[tri[a, b]]]['name'] for (a, b), q in zip(P, s) if q > 4 and tri[a, b] >= 0]
        nhieu = sorted({t: ten.count(t) for t in ten}.items(), key=lambda x: -x[1])[:4]
        print(f'{bo}-{i:02d}: lệch giữa {np.median(s):.2f} mm, 95% dưới {np.percentile(s, 95):.2f} mm, quá 4 mm {le:.2f}% {nhieu}', flush=True)
print('KHỐI KHỚP (lệch quá 4 mm chỉ ở mép vật, dưới 1,5% số tia)' if not xau else 'XEM LẠI')
