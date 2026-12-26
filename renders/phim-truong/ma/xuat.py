# -*- coding: utf-8 -*-
"""Xuất khối trùng khít khối đã dựng hình: out/mesh.bin, out/scene.json; và out/views.json theo các hình đang có.
  TEX=... python xuat.py [thư-mục-out]            (đủ cả)
  TEX=... python xuat.py --chi-views               (chỉ ghi lại views.json)
Khối dựng hình có hơn 600 nghìn tam giác. Mỗi lưới được rút gọn tới khi sai lệch chạm mức cho phép (0,7 mm; đồ trên trần 1,1 mm),
chi tiết mỏng nằm sát mặt khác (phím, ốc, chữ) bỏ hẳn vì chỉ cần có trong hình.
Vị trí uint16 x3 theo hộp min..max từng lưới, chỉ số u16 hoặc u32, little endian. Mét, X phải, Y vào trong, Z lên."""
import sys, os, re, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import duong_may as DM

RIENG = ('san', 'tuong-sau', 'tuong-phai', 'tuong-truoc', 'tuong-trai', 'tran', 'phong-giay')      # không gộp, để trang dễ gọi riêng
SAI = {'tran': 1.1e-3, 'phong': 1.0e-3}
SAI0 = .7e-3


def lay(me):
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    return v.reshape(-1, 3).astype(np.float64), t.reshape(-1, 3)


def don(v, t):
    """Lượng tử uint16, gộp đỉnh trùng, bỏ tam giác suy biến."""
    lo, hi = v.min(0), v.max(0)
    d = np.where(hi - lo > 1e-9, hi - lo, 1)
    q = np.round((v - lo) / d * 65535).astype(np.uint16)
    k = q[:, 0].astype(np.uint64) << 32 | q[:, 1].astype(np.uint64) << 16 | q[:, 2].astype(np.uint64)
    u, i0, inv = np.unique(k, return_index=True, return_inverse=True)
    q, t = q[i0], inv.reshape(-1)[t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    p = lo + q / 65535. * d
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    t = t[np.linalg.norm(n, axis=1) > 1e-11]
    dung_, inv = np.unique(t, return_inverse=True)
    return q[dung_], inv.reshape(-1, 3), lo, hi


def cay(v, t):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True)


def bo_vun(v, t, sai):
    """Bỏ các mảnh rời mỏng nằm sát mặt khác: mọi đỉnh của mảnh cách phần còn lại dưới mức cho phép."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    # nối theo vị trí để hai mặt chung đỉnh trùng chỗ vẫn là một mảnh
    k = np.round(v * 2e5).astype(np.int64)
    _, chung = np.unique(k, axis=0, return_inverse=True)
    chung = chung.reshape(-1)
    n = chung.max() + 1
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]])
    c, nhan = connected_components(coo_matrix((np.ones(len(e)), (chung[e[:, 0]], chung[e[:, 1]])), (n, n)), directed=False)
    if c < 2:
        return t
    manh_t = nhan[chung[t[:, 0]]]
    manh_v = nhan[chung]
    B = cay(v, t)
    bo = set()
    dem = np.bincount(manh_t, minlength=c)
    for m in np.argsort(dem, kind='stable'):
        if dem[m] == 0 or dem[m] > 1200:
            continue
        P = v[np.unique(t[manh_t == m])]
        if np.linalg.norm(P.max(0) - P.min(0)) > .30:
            continue
        ok = True
        for p in P[::max(1, len(P) // 40)]:
            if not any(manh_t[q[2]] != m and manh_t[q[2]] not in bo for q in B.find_nearest_range(p.tolist(), sai)):
                ok = False
                break
        if ok:
            bo.add(int(m))
    return t[~np.isin(manh_t, list(bo))] if bo else t


def lech(va, ta, vb, tb, rs):
    """Khoảng cách từ các điểm rải trên lưới a tới lưới b."""
    B = cay(vb, tb)
    P = np.vstack([va[np.unique(ta)], va[ta].mean(1), (va[ta[:, 0]] + va[ta[:, 1]]) / 2])
    if len(P) > 9000:
        P = P[rs.choice(len(P), 9000, replace=False)]
    # rải thêm theo diện tích: mặt dài (dầm, ống, tường) chỉ có đỉnh ở hai đầu
    A = va[ta]
    s = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1)
    k = rs.choice(len(ta), 5000, p=s / s.sum())
    u, w = np.sqrt(rs.rand(5000, 1)), rs.rand(5000, 1)
    P = np.vstack([P, A[k, 0] * (1 - u) + A[k, 1] * u * (1 - w) + A[k, 2] * u * w])
    d = np.array([B.find_nearest(p)[3] or 0 for p in P.tolist()])
    return d


def rut(ten, v, t, sai):
    """Rút tam giác tới mức nhỏ nhất mà sai lệch hai chiều vẫn dưới sai."""
    import bpy
    if len(t) < 40:
        return v, t
    t = bo_vun(v, t, sai * 1.3)
    if len(t) < 40:
        return v, t
    me = bpy.data.meshes.new('_rut')
    me.from_pydata(v.tolist(), [], t.tolist())
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bm.to_mesh(me)
    bm.free()
    v0, t0 = lay(me)
    o = bpy.data.objects.new('_rut', me)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new('d', 'DECIMATE')
    d.decimate_type, d.use_collapse_triangulate = 'COLLAPSE', True
    rs = np.random.RandomState(1)
    tot, lo, hi = (v0, t0), 0., 1.
    for _ in range(9):
        r = (lo * hi) ** .5 if lo > 0 else hi * .35
        d.ratio = r
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        a, b = lay(e.data)
        if len(b) < 4:
            lo = r
            continue
        x, y = lech(v0, t0, a, b, rs), lech(a, b, v0, t0, rs)
        ok = max(np.percentile(x, 99.5), np.percentile(y, 99.5)) < sai and max(x.max(), y.max()) < sai * 2
        if ok:
            tot, hi = (a.copy(), b.copy()), r
        else:
            lo = r
        if lo > 0 and hi / lo < 1.12:
            break
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    return tot


def xuat(ra):
    import bpy
    from mathutils import Matrix
    import canh
    canh.dung_canh()
    t0 = time.time()
    M, NO, buf, chi = [], [], bytearray(), {}

    def them(ten, v, t):
        q, t, lo, hi = don(v, t)
        while len(buf) % 4:
            buf.append(0)
        a = len(buf)
        buf.extend(q.astype('<u2').tobytes())
        while len(buf) % 4:
            buf.append(0)
        b = len(buf)
        kieu = 'u16' if len(q) <= 65535 else 'u32'
        buf.extend(t.astype('<u2' if kieu == 'u16' else '<u4').tobytes())
        M.append(dict(name=ten, vertices=len(q), triangles=len(t), position=a, index=b, indexType=kieu,
                      min=[round(float(x), 6) for x in lo], max=[round(float(x), 6) for x in hi]))
        return len(M) - 1

    def nut(i, loai, mat, **k):
        NO.append(dict(mesh=i, kind=loai, matrix=[round(float(mat[r][c]), 7) for c in range(4) for r in range(4)], **k))

    obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('xuat')]
    dem = {}
    for o in obs:
        dem[o.data.name] = dem.get(o.data.name, 0) + 1
    gom, truoc = {}, 0
    for o in obs:
        k = o.get('kind', 'static')
        g = o.get('tram') or 'khac'
        lap = dem[o.data.name] > 1
        sai = SAI.get(g, SAI0)
        v, t = lay(o.data)
        truoc += len(t)
        if k == 'static' and not lap and o.name not in RIENG:
            gom.setdefault(g, []).append((o, *rut(o.name, v, t, sai)))
            continue
        if o.data.name not in chi:
            a, b = rut(o.name, v, t, sai) if k != 'tv' else (v, t)
            chi[o.data.name] = them(o.data.name if lap else o.name, a, b)
        e = dict(name=o.name, group=g)
        if k == 'tv':                                                   # bốn góc: trên trái, trên phải, dưới phải, dưới trái (nhìn vào màn hình)
            c = [o.matrix_world @ o.data.vertices[i].co for i in (3, 2, 1, 0)]
            e['corners'] = [[round(x, 5) for x in p] for p in c]
        nut(chi[o.data.name], k, o.matrix_world, **e)
    for g, L in sorted(gom.items()):
        V, T, n = [], [], 0
        for o, v, t in L:
            m = np.array(o.matrix_world)
            V.append(v @ m[:3, :3].T + m[:3, 3])
            T.append((t[:, ::-1] if np.linalg.det(m[:3, :3]) < 0 else t) + n)
            n += len(v)
        V, T = np.vstack(V), np.vstack(T)
        goc = np.round((V.min(0) + V.max(0)) / 2, 3)
        ten = g + '-do' if g in RIENG else g                              # đồ đi kèm phông, trần: tránh trùng tên với tấm chính
        nut(them(ten, V - goc, T), 'static', Matrix.Translation(goc), name=ten, group=g)
    tong = sum(M[n['mesh']]['triangles'] for n in NO)
    os.makedirs(ra, exist_ok=True)

    def ghi(ten, b):
        with open(os.path.join(ra, ten + '.tam'), 'wb') as f:
            f.write(b)
        os.replace(os.path.join(ra, ten + '.tam'), os.path.join(ra, ten))
    ghi('mesh.bin', bytes(buf))
    ghi('scene.json', json.dumps(dict(units='m', up='Z', meshes=M, nodes=NO), ensure_ascii=False, separators=(',', ':')).encode())
    print(f'dựng hình {truoc} tam giác -> vẽ ra {tong}, lưu', sum(m['triangles'] for m in M), '| lưới', len(M), '| nút', len(NO), '| mesh.bin', len(buf) // 1024, f'KB | {time.time() - t0:.0f}s')
    for m, n in sorted(((m['triangles'], m['name']) for m in M), reverse=True)[:16]:
        print('  ', n, m)
    lon = sorted(((len(t), o.name, g) for g, L in gom.items() for o, v, t in L), reverse=True)[:24]
    print('  vật nặng nhất:', ', '.join(f'{b} {a}' for a, b, _ in lon))
    return tong


def views(ra):
    """views.json theo các tệp đang có. layers: tên lớp có thật; lamps: mỗi lớp gồm những nhóm đèn nào."""
    from PIL import Image
    import dung
    V = []

    def them(ten, bo, e, l, p, lop):
        a, b = lop
        F = {'a': f'views/{ten}-a.webp'} | ({'b': f'views/{ten}-b.webp'} if b else {})
        co = None
        du = True
        for f in F.values():
            try:
                q = list(Image.open(os.path.join(ra, f)).size)
                du = du and (co is None or co == q)
                co = q
            except OSError:
                du = False
        V.append(dict(name=ten, set=bo, ready=bool(du), fovX=DM.FOV[bo], size=co or {'d': [1600, 1000], 'm': [900, 1600], 'fill': [1280, 960]}[bo], eye=[round(float(x), 4) for x in e], look=[round(float(x), 4) for x in l],
                      p=p, layers=list(F), files=F, lamps={'a': list(a)} | ({'b': list(b)} if b else {})) | (dict(stop=True) if p is not None and DM.P.index(p) in DM.DUNG else {}))
    for bo, moc in (('d', DM.D), ('m', DM.M)):
        for i, (e, l) in enumerate(moc):
            them(f'{bo}-{i:02d}', bo, e, l, DM.P[i], DM.LOP[i])
    bu = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')
    if os.path.exists(bu):
        for i, c in enumerate(json.load(open(bu))):
            them(f'fill-{i:02d}', 'fill', c['eye'], c['look'], None, (DM.DU, ()))
    # hình cộng thêm ở trạng thái đèn khác và công thức từng đoạn; chỉ ghi những gì đã có tệp
    va, doan, theo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'va.json'), {}, {v['name']: v for v in V}
    if os.path.exists(va):
        va = json.load(open(va))
        for n, k in va['them']:
            f = f'views/{n}-s{k}.webp'
            if os.path.exists(os.path.join(ra, f)):
                theo[n]['files'][f's{k}'] = f
                theo[n]['lamps'][f's{k}'] = list(DM.DU[:k + 1])
                theo[n].setdefault('extra', []).append(f's{k}')
                theo[n]['extraSize'] = list(Image.open(os.path.join(ra, f)).size)
        for bo, ds in va['doan'].items():
            doan[bo] = [dict(p=[DM.P[i], DM.P[i + 1]], lamps=list(DM.LOP[i + 1][0]), use=[[n, x] for n, x in q if all(y in theo[n]['files'] for y in x) and theo[n]['ready']]) for i, q in enumerate(ds)]
    lot = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lot.json')             # màu lót từng vật (ma/mau_lot.py)
    for v in V:                                                                            # bản đồ độ tin (ma/do_tin.py)
        if os.path.exists(os.path.join(ra, 'views', v['name'] + '-w.webp')):
            v['trust'] = f"views/{v['name']}-w.webp"
    s = json.dumps(dict(exposure=dung.E, groupGain=dung.KHUECH, encoding='y = clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14), 0, 1) ** (1/2.2), c = anh tuyen tinh * exposure',
                        combine='linear(a) + t * linear(b)', segments=doan, views=V) | (dict(fallback=json.load(open(lot))) if os.path.exists(lot) else {}), ensure_ascii=False, indent=1)
    s = re.sub(r'\[[^][{}]*\]', lambda m: re.sub(r'\s+', ' ', m[0]).replace('[ ', '[').replace(' ]', ']'), s)              # danh sách ngắn thì gọn trên một dòng
    t = os.path.join(ra, 'views.json')
    open(t + '.tam', 'w').write(s)
    os.replace(t + '.tam', t)
    print('views.json', sum(v['ready'] for v in V), '/', len(V), 'góc đã đủ lớp')


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    ra = A[0] if A else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
    if '--chi-views' not in sys.argv:
        xuat(ra)
    views(ra)
