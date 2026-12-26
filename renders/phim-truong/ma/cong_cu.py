# -*- coding: utf-8 -*-
"""Công cụ dựng khối bằng mã cho cảnh kệ đồ nghề. Đơn vị: mét. X sang phải, Y vào trong, Z lên."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

GOC = {}          # tên -> bộ sưu tập
TRAM_HIEN = [None]  # trạm đang dựng (ghi vào từng đồ vật)


def bo_suu_tap(ten):
    if ten not in GOC:
        c = bpy.data.collections.new(ten)
        bpy.context.scene.collection.children.link(c)
        GOC[ten] = c
    return GOC[ten]


def ma_tran(loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0):
    """rot tính bằng độ, thứ tự XYZ."""
    r = Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4()
    s = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
    return Matrix.Translation(Vector(loc)) @ r @ Matrix.Diagonal((*s, 1))


def dat(ten, me, vl=None, M=None, loai='static', xuat=True, nhom='canh', tron=35):
    """Đặt lưới vào cảnh. loai: static | glass | tv | sky. xuat=False: chỉ có trong hình, không xuất khối."""
    ob = bpy.data.objects.new(ten, me)
    bo_suu_tap(nhom).objects.link(ob)
    if vl is not None and not len(me.materials):          # clear() sẽ xoá chỉ số vật liệu của mặt
        for v in (vl if isinstance(vl, (list, tuple)) else [vl]):
            me.materials.append(v)
    if M is not None:
        ob.matrix_world = M
    ob['kind'] = loai
    ob['xuat'] = bool(xuat)
    if TRAM_HIEN[0] is not None:
        ob['tram'] = TRAM_HIEN[0]
    if tron is not None:
        lam_tron(me, tron)
    return ob


def lam_tron(me, goc):
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if goc < 180:
        me.set_sharp_from_angle(angle=math.radians(goc))
    me.update()


def luoi(ten, V, F, uv=None, chat=None):
    """V: danh sách đỉnh, F: danh sách mặt, uv: hàm(đỉnh số) -> (u,v) hoặc danh sách theo đỉnh."""
    me = bpy.data.meshes.new(ten)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    if uv is not None:
        lay = me.uv_layers.new(name='UV')
        idx = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get('vertex_index', idx)
        U = np.asarray(uv, dtype=np.float32)
        lay.data.foreach_set('uv', U[idx].ravel())
    if chat is not None:
        me.polygons.foreach_set('material_index', chat)
    me.update()
    return me


def tu_bm(ten, bm, phap=True):
    if phap:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return me


def tien(ten, ho, n=48, kin=True, goc=(0, 360), chat=None):
    """Khối tiện quanh trục Z từ hồ sơ [(r, z), ...]. chat: chỉ số vật liệu cho từng đoạn hồ sơ."""
    a0, a1 = math.radians(goc[0]), math.radians(goc[1])
    vong = abs(goc[1] - goc[0]) >= 359.9
    cot = n if vong else n + 1
    V, dong = [], []
    for r, z in ho:
        if r < 1e-7:
            dong.append([len(V)] * cot)
            V.append((0, 0, z))
        else:
            d = []
            for i in range(cot):
                t = a0 + (a1 - a0) * i / n
                d.append(len(V))
                V.append((r * math.cos(t), r * math.sin(t), z))
            dong.append(d)
    F, C = [], []
    for j in range(len(ho) - 1):
        for i in range(n):
            i2 = (i + 1) % cot if vong else i + 1
            q = [dong[j][i], dong[j][i2], dong[j + 1][i2], dong[j + 1][i]]
            u = []
            for k in q:
                if k not in u:
                    u.append(k)
            if len(u) >= 3:
                F.append(u)
                C.append(chat[j] if chat else 0)
    return luoi(ten, V, F, chat=C)


def vat(p, r, n=3):
    """Bo góc một hồ sơ 2D: p danh sách điểm, r bán kính (số hoặc danh sách, 0 = để góc nhọn)."""
    ra = []
    N = len(p)
    R = r if isinstance(r, (list, tuple)) else [r] * N
    for i, q in enumerate(p):
        if i in (0, N - 1) or R[i] <= 0:
            ra.append(tuple(q))
            continue
        a, b, c = Vector(p[i - 1]), Vector(q), Vector(p[i + 1])
        u, w = (a - b), (c - b)
        lu, lw = u.length, w.length
        if lu < 1e-9 or lw < 1e-9:
            ra.append(tuple(q))
            continue
        u, w = u / lu, w / lw
        cos = max(-1, min(1, u.dot(w)))
        t = R[i] / max(1e-6, math.tan(math.acos(cos) / 2))
        t = min(t, lu * .49, lw * .49)
        A, B = b + u * t, b + w * t
        for k in range(n + 1):
            s = k / n
            ra.append(tuple((1 - s) ** 2 * A + 2 * s * (1 - s) * b + s * s * B))
    return ra


def hop(ten, w, d, h, r=0.0015, n=2, goc_tren=None):
    """Hộp vát cạnh, tâm đáy ở gốc: X ±w/2, Y ±d/2, Z 0..h."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, (v.co.z + .5) * h))
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, w * .45, d * .45, h * .45), segments=n, profile=.5, affect='EDGES', clamp_overlap=True)
    return tu_bm(ten, bm)


def tam(ten, da, day, r=0.0008, n=2):
    """Tấm từ đa giác 2D (XY) dày theo Z 0..day, vát hai mặt."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in da]
    f = bm.faces.new(vs)
    e = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [g for g in e['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, day))
    bm.normal_update()
    if r > 0:
        ed = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9]
        bmesh.ops.bevel(bm, geom=ed, offset=min(r, day * .45), segments=n, profile=.5, affect='EDGES', clamp_overlap=True)
    return tu_bm(ten, bm)


def chu_nhat_bo(w, h, r, n=6, tam_=(0, 0)):
    """Đa giác chữ nhật bo góc."""
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            P.append((tam_[0] + cx + r * math.cos(a), tam_[1] + cy + r * math.sin(a)))
    return P


def duong_cong(P, n=12, kin=False):
    """Catmull-Rom qua các điểm, n đoạn mỗi nhịp."""
    P = [Vector(p) for p in P]
    N = len(P)
    ra = []
    m = N if kin else N - 1
    for i in range(m):
        if kin:
            a, b, c, d = P[(i - 1) % N], P[i], P[(i + 1) % N], P[(i + 2) % N]
        else:
            b, c = P[i], P[i + 1]
            a = P[i - 1] if i > 0 else b * 2 - c
            d = P[i + 2] if i + 2 < N else c * 2 - b
        for k in range(n):
            t = k / n
            ra.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not kin:
        ra.append(P[-1])
    return ra


def nam_san(D, r, san=0.):
    """Đường cong của dây chạm sàn: chỗ nào lượn xuống dưới mặt sàn thì cho nằm trên sàn."""
    return [Vector((p[0], p[1], max(p[2], san + r + .0004))) for p in D]


def ong(ten, P, r, n=12, kin=False, nap=True, tiet=None):
    """Ống quét dọc đường P. r: số hoặc hàm(t 0..1). tiet: đa giác tiết diện [(a,b)] (đơn vị tương đối theo r)."""
    P = [Vector(p) for p in P]
    N = len(P)
    T = []
    for i in range(N):
        a = P[(i - 1) % N] if (kin or i > 0) else P[i]
        b = P[(i + 1) % N] if (kin or i < N - 1) else P[i]
        t = (b - a)
        T.append(t.normalized() if t.length > 1e-12 else Vector((0, 0, 1)))
    ref = Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((1, 0, 0))
    u = (ref - T[0] * ref.dot(T[0])).normalized()
    khung = [u]
    for i in range(1, N):
        ax = T[i - 1].cross(T[i])
        if ax.length > 1e-9:
            g = math.atan2(ax.length, T[i - 1].dot(T[i]))
            u = Matrix.Rotation(g, 3, ax.normalized()) @ u
        u = (u - T[i] * u.dot(T[i])).normalized()
        khung.append(u)
    if kin:   # khử xoắn dồn
        w = khung[0]
        g = math.atan2(T[0].dot(khung[-1].cross(w)), khung[-1].dot(w))
        khung = [Matrix.Rotation(g * i / (N - 1), 3, T[i]) @ khung[i] for i in range(N)]
    td = tiet or [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    n = len(td)
    V, F, U = [], [], []
    L = 0
    for i in range(N):
        if i:
            L += (P[i] - P[i - 1]).length
        R = r(i / (N - 1)) if callable(r) else r
        w = T[i].cross(khung[i])
        for k, (a, b) in enumerate(td):
            V.append(P[i] + (khung[i] * a + w * b) * R)
            U.append((L, k / n))
    m = N if kin else N - 1
    for i in range(m):
        j = (i + 1) % N
        for k in range(n):
            k2 = (k + 1) % n
            F.append((i * n + k, i * n + k2, j * n + k2, j * n + k))
    if nap and not kin:
        F.append(tuple(reversed(range(n))))
        F.append(tuple((N - 1) * n + k for k in range(n)))
    return luoi(ten, V, F, uv=U)


def to_giay(ten, w, h, nx=12, ny=8, f=None, tam_=True):
    """Tờ giấy phẳng XY (gốc ở tâm hoặc góc trái dưới), f(u,v)->dz hoặc (dx,dy,dz) làm cong. UV đủ tờ."""
    V, U, F = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x, y = (u - .5 if tam_ else u) * w, (v - .5 if tam_ else v) * h
            z = 0
            if f:
                q = f(u, v)
                if isinstance(q, (int, float)):
                    z = q
                else:
                    x, y, z = x + q[0], y + q[1], q[2]
            V.append((x, y, z))
            U.append((u, v))
    s = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * s + i
            F.append((a, a + 1, a + 1 + s, a + s))
    return luoi(ten, V, F, uv=U)


def gop(ten, ds):
    """Gộp nhiều lưới [(me, Matrix, chỉ số vật liệu hoặc None)] thành một lưới."""
    bm = bmesh.new()
    lay = None
    for me, M, mi in ds:
        t = bmesh.new()
        t.from_mesh(me)
        t.transform(M)
        if mi is not None:
            for f in t.faces:
                f.material_index = mi
        tmp = bpy.data.meshes.new('_t')
        t.to_mesh(tmp)
        t.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return me


def nhieu(p, s=1.0):
    from mathutils import noise
    return noise.noise(Vector(p) * s)


def uv_hop(me, ti_le=1.0, truc=None):
    """UV chiếu hộp theo mét (mỗi mặt lấy hai trục vuông góc với pháp tuyến)."""
    lay = me.uv_layers.get('UV') or me.uv_layers.new(name='UV')
    for p in me.polygons:
        n = p.normal
        a = max(range(3), key=lambda i: abs(n[i])) if truc is None else truc
        i, j = [(1, 2), (0, 2), (0, 1)][a]
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co
            lay.data[l].uv = (c[i] * ti_le, c[j] * ti_le)
