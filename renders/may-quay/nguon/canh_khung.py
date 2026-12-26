# -*- coding: utf-8 -*-
"""Đo hộp bao của máy quay trên khung hình và giải tham số khung đầu (khoảng cách, chỗ đặt ngang)."""
import sys
import bpy
import numpy as np
from mathutils import Matrix
import canh
from chung import lam_sach
from duong_may import CAM, Duong
from may_quay import dung_may


def diem():
    lam_sach(); goc, la = dung_may(); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in goc.children_recursive:
        if o.type != "MESH" or o.hide_render:
            continue
        e = o.evaluated_get(dg); m = e.to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", c)
        M = np.array(o.matrix_world); P.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
    return np.vstack(P)


def hop_bao(D, t, P):
    q = D.tai(t); I = np.array(canh.ma_tran_may().inverted() @ q["M"]); I = np.linalg.inv(I)
    v = P @ I[:3, :3].T + I[:3, 3]
    x = 0.5 + v[:, 0] / -v[:, 2] * q["f"] / CAM; y = 0.5 - v[:, 1] / -v[:, 2] * q["f"] / CAM / D.ti
    return x.min(), x.max(), y.min(), y.max()


if __name__ == "__main__":
    P = diem()
    for kieu, trai, phai in (("ngang", 0.443, 0.967), ("doc", 0.085, 0.955)):
        D = Duong(kieu).chuan_day(); d = D.DAU[kieu]
        for _ in range(12):
            a = hop_bao(D, 0, P)
            d["kc"] *= (a[1] - a[0]) / (phai - trai); d["px"] += (trai + phai) / 2 - (a[0] + a[1]) / 2
        print(kieu, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()})
        for t in (0, D.moc[0], 20, 30, 40, D.moc[1]):
            print("  ", t, [round(float(x) * 100, 1) for x in hop_bao(D, t, P)])
