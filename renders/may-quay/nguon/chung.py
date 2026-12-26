# -*- coding: utf-8 -*-
"""Đồ nghề chung: dựng lưới có vát cạnh, vật liệu nút, đường dẫn.

Mọi kích thước truyền vào các hàm dựng là MI-LI-MÉT đời thật; lưới tạo ra tính bằng mét.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

MM = 0.001
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # renders/may-quay
KHO = os.path.dirname(os.path.dirname(GOC))                                 # gốc kho mã
TAM = os.environ.get("MQ_TAM", os.path.join(GOC, "tam"))                    # tệp trung gian, không commit
os.makedirs(TAM, exist_ok=True)

# Bảng màu công ty (sRGB)
XANH_REU, CAM_DAT, XANH_XAM, XANH_DEM, GIAY = "#123A32", "#C6572B", "#AAB79A", "#0E2338", "#F4F1EA"


def tuyen_tinh(c):
    """sRGB (hex hoặc bộ ba 0..1) -> tuyến tính."""
    if isinstance(c, str):
        c = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def lam_sach():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ----------------------------------------------------------------- lưới

def vao_canh(o, cha=None):
    bpy.context.scene.collection.objects.link(o)
    if cha is not None:
        o.parent = cha
    return o


def luoi(ten, v, f, mat=None, cha=None, goc=30, phap=None, uv=None, muot=True):
    """v tính bằng mm. goc: ngưỡng cạnh sắc (độ). phap: pháp tuyến từng đỉnh. uv: hàm(loop)->(u,v) hoặc mảng loop."""
    me = bpy.data.meshes.new(ten)
    v = np.asarray(v, dtype=np.float64) * MM
    me.from_pydata(v.tolist(), [], [tuple(int(i) for i in q) for q in f])
    if uv is not None:
        lop = me.uv_layers.new(name="UV")
        lop.data.foreach_set("uv", np.asarray(uv, dtype=np.float32).ravel())
    if muot:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
        if phap is not None:
            me.normals_split_custom_set_from_vertices(np.asarray(phap, dtype=np.float32).tolist())
        elif goc:
            me.set_sharp_from_angle(angle=math.radians(goc))
    me.update()
    o = bpy.data.objects.new(ten, me)
    if mat is not None:
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
            me.materials.append(m)
    return vao_canh(o, cha)


def vat(o, rong=0.5, doan=3, goc=30, cung=True, mat=-1):
    """Vát cạnh thật, giữ mặt phẳng phẳng (harden normals)."""
    m = o.modifiers.new("vat", "BEVEL")
    m.width = rong * MM
    m.segments = doan
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(goc)
    m.harden_normals = cung
    m.miter_outer = "MITER_ARC" if doan > 1 else "MITER_SHARP"
    m.use_clamp_overlap = True
    if mat >= 0:
        m.material = mat
    return o


def hop(ten, tam, kich, bo=0.6, doan=3, mat=None, cha=None, mat_canh=-1):
    """Khối hộp theo tâm + kích thước (mm)."""
    c, k = np.array(tam, float), np.array(kich, float) / 2
    v = [c + k * np.array(s) for s in
         [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = luoi(ten, v, f, mat, cha, goc=None)
    return vat(o, bo, doan, mat=mat_canh) if bo else o


def bo_goc(pts, kin=False, n=5):
    """Đa tuyến [(a, b, bo)] -> điểm + pháp tuyến đã bo tròn góc. Pháp tuyến ở bên trái hướng đi (a tăng -> +b)."""
    P = [np.array(p[:2], float) for p in pts]
    R = [(p[2] if len(p) > 2 else 0.0) for p in pts]
    N = len(P)
    ra, nr = [], []

    def phap(d):
        return np.array([-d[1], d[0]])

    for i in range(N):
        if not kin and i in (0, N - 1):
            d = (P[1] - P[0]) if i == 0 else (P[-1] - P[-2])
            d = d / np.linalg.norm(d)
            ra.append(P[i]); nr.append(phap(d))
            continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        d1, d2 = b - a, c - b
        l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
        d1, d2 = d1 / l1, d2 / l2
        n1, n2 = phap(d1), phap(d2)
        cosq = float(np.clip(np.dot(d1, d2), -1, 1))
        q = math.acos(cosq)
        if q < 1e-4:
            ra.append(b); nr.append(n1)
            continue
        if R[i] <= 0:                                  # góc sắc: tách đôi đỉnh
            ra.append(b); nr.append(n1)
            ra.append(b.copy()); nr.append(n2)
            continue
        t = min(R[i] * math.tan(q / 2), 0.49 * l1, 0.49 * l2)
        r = t / math.tan(q / 2)
        s = np.sign(d1[0] * d2[1] - d1[1] * d2[0]) or 1.0
        o = b - d1 * t + n1 * r * s                    # tâm cung
        for k in range(n + 1):
            g = k / n * q
            nn = (n1 * math.sin(q - g) + n2 * math.sin(g)) / math.sin(q)
            nn /= np.linalg.norm(nn)
            ra.append(o - nn * r * s); nr.append(nn)
    return np.array(ra), np.array(nr)


def tien(ten, pts, mat=None, cha=None, doan=256, n=5, tam=(0, 0), kin=False, uv_dai=None):
    """Tiện tròn quanh trục X: pts = [(x, r, bo)], đi từ sau ra trước ở mặt ngoài thì pháp tuyến hướng ra."""
    p, nn = bo_goc(pts, kin=kin, n=n)
    if kin:
        p, nn = np.vstack([p, p[:1]]), np.vstack([nn, nn[:1]])
    m = len(p)
    q = np.arange(doan) * 2 * math.pi / doan
    c, s = np.cos(q), np.sin(q)
    v = np.empty((m * doan, 3)); vn = np.empty_like(v)
    for i in range(m):
        v[i * doan:(i + 1) * doan] = np.stack([np.full(doan, p[i, 0]), tam[0] + p[i, 1] * c, tam[1] + p[i, 1] * s], 1)
        vn[i * doan:(i + 1) * doan] = np.stack([np.full(doan, nn[i, 0]), nn[i, 1] * c, nn[i, 1] * s], 1)
    dl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    L = uv_dai or max(dl[-1], 1e-9)
    f, uv = [], []
    for i in range(m - 1):
        if np.linalg.norm(p[i + 1] - p[i]) < 1e-7:
            continue
        for j in range(doan):
            k = (j + 1) % doan
            f.append((i * doan + j, i * doan + k, (i + 1) * doan + k, (i + 1) * doan + j))
            a, b = j / doan, (j + 1) / doan
            y0, y1 = dl[i] / L, dl[i + 1] / L
            uv += [(a, y0), (b, y0), (b, y1), (a, y1)]
    return luoi(ten, v, f, mat, cha, goc=None, phap=vn, uv=uv)


def dun(ten, poly, a, b, truc="y", mat=None, cha=None, bo=0.6, doan=3, goc=30, mat_canh=-1):
    """Đùn một đa giác 2D (mm) theo trục. truc: 'x' -> poly là (y,z); 'y' -> (x,z); 'z' -> (x,y)."""
    p = np.array([q[:2] for q in poly], float)
    if (np.roll(p[:, 0], -1) * p[:, 1] - p[:, 0] * np.roll(p[:, 1], -1)).sum() > 0:
        p = p[::-1]                                    # đưa về ngược chiều kim đồng hồ
    n = len(p)

    def d(t):
        if truc == "x":
            return [(t, q[0], q[1]) for q in p]
        if truc == "y":
            return [(q[0], t, q[1]) for q in p]
        return [(q[0], q[1], t) for q in p]
    v = d(a) + d(b)
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = luoi(ten, v, f, mat, cha, goc=None)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), dtype=bool))
    if bo:
        vat(o, bo, doan, goc=goc, mat=mat_canh)
    else:
        o.data.set_sharp_from_angle(angle=math.radians(goc))
    return o


def tam_phay(ten, u0, u1, v0, v1, w0, w1, hoc, dat, mat=None, cha=None, bo=0.35, doan=2, mat_canh=-1):
    """Tấm phay hốc chữ nhật: hoc = [(u0,u1,v0,v1,sau)] (sau âm = gờ nổi). dat(u,v,w)->(x,y,z)."""
    us = sorted({u0, u1, *[h[0] for h in hoc], *[h[1] for h in hoc]})
    vs = sorted({v0, v1, *[h[2] for h in hoc], *[h[3] for h in hoc]})
    D = np.zeros((len(us) - 1, len(vs) - 1))
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            mu, mv = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            for h in hoc:
                if h[0] < mu < h[1] and h[2] < mv < h[3]:
                    D[i, j] = h[4]
    kho, V, F = {}, [], []

    def dinh(u, v, w):
        k = (round(u, 4), round(v, 4), round(w, 4))
        if k not in kho:
            kho[k] = len(V); V.append(dat(u, v, w))
        return kho[k]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            w = w1 - D[i, j]
            F.append([dinh(us[i], vs[j], w), dinh(us[i + 1], vs[j], w), dinh(us[i + 1], vs[j + 1], w), dinh(us[i], vs[j + 1], w)])
            for (di, dj, a, b) in ((1, 0, (us[i + 1], vs[j]), (us[i + 1], vs[j + 1])), (0, 1, (us[i + 1], vs[j + 1]), (us[i], vs[j + 1])),
                                   (-1, 0, (us[i], vs[j + 1]), (us[i], vs[j])), (0, -1, (us[i], vs[j]), (us[i + 1], vs[j]))):
                ii, jj = i + di, j + dj
                ngoai = not (0 <= ii < D.shape[0] and 0 <= jj < D.shape[1])
                w2 = w0 if ngoai else w1 - D[ii, jj]
                if w2 < w - 1e-6:
                    F.append([dinh(*a, w), dinh(*a, w2), dinh(*b, w2), dinh(*b, w)])
    o = luoi(ten, V, F, mat, cha, goc=None)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), dtype=bool))
    return vat(o, bo, doan, mat=mat_canh)


def khoet(o, tru, truoc=True):
    """Khoét lỗ bằng Boolean, đặt trước lượt vát để mép lỗ cũng được vát."""
    m = o.modifiers.new("khoet", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = tru
    m.solver = "EXACT"
    tru.hide_render = True
    tru.hide_viewport = False
    tru.display_type = "WIRE"
    if truoc:
        while o.modifiers[0].name != m.name:
            bpy.context.view_layer.objects.active = o
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0)
    return o


def tru_tron(ten, ds, truc="z", cha=None, doan=40):
    """Gộp nhiều hình trụ (tâm x,y,z ; r ; nửa dài) thành một lưới để khoét."""
    V, F = [], []
    for (x, y, z, r, h) in ds:
        b = len(V)
        for s in (-1, 1):
            for k in range(doan):
                q = 2 * math.pi * k / doan
                a, c = r * math.cos(q), r * math.sin(q)
                V.append({"z": (x + a, y + c, z + s * h), "x": (x + s * h, y + a, z + c), "y": (x + a, y + s * h, z + c)}[truc])
        F.append([b + k for k in range(doan)][::-1]); F.append([b + doan + k for k in range(doan)])
        F += [[b + k, b + (k + 1) % doan, b + doan + (k + 1) % doan, b + doan + k] for k in range(doan)]
    o = luoi(ten, V, F, None, cha, goc=None)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    o.hide_render = True
    return o


def ap_dung(o):
    """Đóng băng modifier thành lưới thật (nhanh hơn khi dựng nhiều khung)."""
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    cu = o.data
    o.data = me
    if cu.users == 0:
        bpy.data.meshes.remove(cu)
    return o


def rong(ten, cha=None):
    o = bpy.data.objects.new(ten, None)
    return vao_canh(o, cha)


# ----------------------------------------------------------------- nút vật liệu

class Nut:
    """Viết cây nút cho gọn: n = Nut('ten'); a = n('ShaderNodeTexNoise', Scale=5); n.noi(a.outputs[0], b.inputs[1])."""

    def __init__(self, ten):
        self.m = bpy.data.materials.new(ten)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.ra = self.t.nodes.new("ShaderNodeOutputMaterial")

    def __call__(self, kieu, _vao=None, **kw):
        nd = self.t.nodes.new(kieu)
        for k, v in kw.items():
            k2 = k.replace("_", " ")
            if hasattr(nd, k) and k not in ("inputs", "outputs"):
                setattr(nd, k, v)
            elif k2 in nd.inputs:
                self.dat(nd.inputs[k2], v)
            else:
                raise KeyError(f"{kieu}: {k} không có; có {[i.name for i in nd.inputs]}")
        for k, v in (_vao or {}).items():
            self.dat(nd.inputs[k], v)
        return nd

    def dat(self, vao, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, vao)
        elif isinstance(v, bpy.types.Node):
            self.t.links.new(v.outputs[0], vao)
        else:
            if vao.type == "RGBA" and hasattr(v, "__len__") and len(v) == 3:
                v = (*v, 1.0)
            vao.default_value = v

    def toan(self, op, a, b=0.0, c=None, kep=False):
        nd = self.t.nodes.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = kep
        self.dat(nd.inputs[0], a)
        if len(nd.inputs) > 1:
            self.dat(nd.inputs[1], b)
        if c is not None:
            self.dat(nd.inputs[2], c)
        return nd.outputs[0]

    def khoang(self, v, a, b, c=0.0, d=1.0, muot=True):
        nd = self.t.nodes.new("ShaderNodeMapRange")
        nd.interpolation_type = "SMOOTHSTEP" if muot else "LINEAR"
        nd.clamp = True
        for i, x in enumerate((v, a, b, c, d)):
            self.dat(nd.inputs[i], x)
        return nd.outputs[0]

    def pha(self, t, a, b, kieu="MIX"):
        nd = self.t.nodes.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        nd.blend_type = kieu
        self.dat(nd.inputs[0], t)
        self.dat(nd.inputs[6], a)
        self.dat(nd.inputs[7], b)
        return nd.outputs[2]

    def anh(self, duong, uv=None, mau=True, noi="Linear", ngoai="EXTEND"):
        nd = self.t.nodes.new("ShaderNodeTexImage")
        ten = os.path.basename(duong)
        im = bpy.data.images.get(ten) or bpy.data.images.load(duong)
        im.name = ten
        if not mau:
            im.colorspace_settings.name = "Non-Color"
        nd.image = im
        nd.interpolation = noi
        nd.extension = ngoai
        if uv is not None:
            self.dat(nd.inputs[0], uv)
        return nd

    def xong(self, shader):
        self.dat(self.ra.inputs[0], shader)
        return self.m
