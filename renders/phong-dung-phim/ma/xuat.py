# -*- coding: utf-8 -*-
"""Xuất khối đúng y khối đã dựng hình: out/mesh.bin, out/scene.json, out/views.json.
  python xuat.py [thư-mục-out]            cả khối và views.json
  python xuat.py [thư-mục-out] --chi-views   chỉ viết lại views.json theo các hình đang có
Vị trí uint16 x3 theo hộp min..max từng lưới, chỉ số u16 hoặc u32, little endian. Toạ độ: mét, X phải, Y vào trong, Z lên."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import duong_may as DM
from ghep import E_A, E_B

NHOM = [  # (nút, các vật gộp vào) theo tiền tố tên; vật không có trong bảng thì đứng riêng
    ('tuong-nan', ('nan-', 'chan-nan-', 'nep-gach')),
    ('tuong-gach', ('gach-', 'tuong-truoc')),
    ('san', ('san-khoi',)), ('tran', ('tran', 'ray', 'den-ray-')), ('tham', ('tham',)),
    ('cua', ('cua', 'tay-cua')), ('vuon', ('vuon',)), ('den-vuon', ('bong-den', 'dui-den')),
    ('ban', ('mat-ban', 'chan-ban', 'mang-day', 'o-luon-day')), ('day-dien', ('day-dien',)),
    ('khung-man', ('vien-man', 'lung-man', 'chan-man')),
    ('den-ban', ('den-ban', 'tay-den', 'chao-den', 'bong-den-ban', 'day-den-ban')),
    ('kich-ban', ('bia-da', 'xap-giay', 'to-kb', 'kep', 'but-chi-1')), ('coc', ('coc', 'ca-phe')),
    ('phan-canh', ('phan-canh', 'but-chi-2')), ('the-mau', ('the-mau',)),
    ('bang-dieu-khien', ('bang', 'bang-de', 'bang-phim', 'con-lan')), ('ban-phim', ('phim',)),
    ('tai-nghe', ('gia-tai-nghe', 'tai-')), ('may-thu', ('may-thu',)), ('micro', ('micro-', 'loc-')),
    ('bang-lap', ('bang-lap', 'bang-thanh', 'bang-ban-le')), ('hop-thiec', ('hop-thiec',)),
    ('ke', ('ke',)), ('do-tren-ke', ('hop-phim', 'sach', 'cuon-phim', 'phim-cuon', 'ruong')), ('cay', ('chau', 'dat-chau', 'la-cay')),
    ('ghe', ('ghe-',)),
]
RIENG = ('man-hinh', 'num', 'kinh-cua', 'loa-0', 'loa-1', 'dem-loa-0', 'dem-loa-1')


def nhom_cua(ten):
    if ten in RIENG:
        return None
    tot, dai = None, -1
    for g, ds in NHOM:
        for d in ds:
            if ten.startswith(d) and len(d) > dai:
                tot, dai = g, len(d)
    return tot


def lay(me):
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    return v.reshape(-1, 3).astype(np.float64), t.reshape(-1, 3)


SAI = [('bong-den', 2.), ('dui-den', 2.), ('ghe-', .8), ('la-cay', .5), ('den-ray', .8), ('chau', .5), ('dat-chau', .8), ('mang-day', .8), ('num', .12), ('bang', .2), ('con-lan', .2), ('coc', .2)]   # mm


def gian(me, ten):
    """Giản lược lưới tới mức thưa nhất mà mặt vẫn lệch dưới ngưỡng (mặc định 0,3 mm), đo hai chiều giữa lưới gốc và lưới thưa."""
    import bpy
    from mathutils.bvhtree import BVHTree
    v0, t0 = lay(me)
    if len(t0) < 300:
        return v0, t0
    nguong = next((q for d, q in SAI if ten.startswith(d)), .3) / 1000
    def mau(v, t):                                                  # đỉnh, giữa cạnh, giữa mặt
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        return np.vstack([v[np.unique(t)], (a + b) / 2, (b + c) / 2, (a + c) / 2, (a + b + c) / 3])
    cay0, P0 = BVHTree.FromPolygons(v0.tolist(), t0.tolist()), mau(v0, t0)
    def lech(v, t):
        cay = BVHTree.FromPolygons(v.tolist(), t.tolist())
        x = 0.
        for C, P in ((cay, P0), (cay0, mau(v, t))):
            for p in P[::max(1, len(P) // 6000)]:
                q = C.find_nearest(p)
                x = max(x, q[3] if q[0] is not None else 1.)
                if x > nguong:
                    return x
        return x
    m0 = bpy.data.meshes.new('_g')                                  # lưới tam giác gộp đỉnh, không kèm UV để cạnh vân không cản việc rút gọn
    u, inv = np.unique(np.round(v0 / 2e-6).astype(np.int64), axis=0, return_inverse=True)
    vv, tt_ = u * 2e-6, inv.reshape(-1)[t0]
    tt_ = tt_[(tt_[:, 0] != tt_[:, 1]) & (tt_[:, 1] != tt_[:, 2]) & (tt_[:, 0] != tt_[:, 2])]
    m0.from_pydata(vv.tolist(), [], tt_.tolist())
    m0.validate()
    ob = bpy.data.objects.new('_g', m0)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE')
    ra = (v0, t0)
    for tl in (.75, .55, .42, .32, .24, .18, .13, .09):
        md.ratio = tl
        dg = bpy.context.evaluated_depsgraph_get()
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        v, t = lay(me2)
        bpy.data.meshes.remove(me2)
        if len(t) < 4 or lech(v, t) > nguong:
            break
        ra = (v, t)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(m0)
    return ra


def don(v, t):
    """Lượng tử uint16, gộp đỉnh trùng, bỏ tam giác suy biến."""
    lo, hi = v.min(0), v.max(0)
    d = np.where(hi - lo > 1e-9, hi - lo, 1)
    q = np.round((v - lo) / d * 65535).astype(np.uint16)
    k = q[:, 0].astype(np.uint64) << np.uint64(32) | q[:, 1].astype(np.uint64) << np.uint64(16) | q[:, 2].astype(np.uint64)
    u, i0, inv = np.unique(k, return_index=True, return_inverse=True)
    q, t = q[i0], inv.reshape(-1)[t]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    t = t[ok]
    p = lo + q / 65535. * d
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    t = t[np.linalg.norm(n, axis=1) > 1e-12]
    dung_ = np.unique(t)                                   # bỏ đỉnh mồ côi
    moi = np.full(len(q), -1, np.int64)
    moi[dung_] = np.arange(len(dung_))
    return q[dung_], moi[t], lo, hi


def xuat(ra, chi_dem=False):
    import bpy, canh
    canh.dung_canh(sang=False)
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
    gom, so_vat, L = {}, [], {}
    for o in obs:
        if o.data.name not in L:
            L[o.data.name] = gian(o.data, o.name)
        so_vat.append((len(L[o.data.name][1]), o.name))
        g = nhom_cua(o.name)
        if g:
            gom.setdefault(g, []).append(o)
            continue
        if o.data.name not in chi:
            chi[o.data.name] = them(o.data.name, *L[o.data.name])
        e = dict(name=o.name)
        if o.get('kind') == 'tv':
            v, _ = lay(o.data)
            v = v @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
            x0, x1, z0, z1, y = v[:, 0].min(), v[:, 0].max(), v[:, 2].min(), v[:, 2].max(), v[:, 1].mean()
            e['corners'] = [[round(float(c), 5) for c in p] for p in ((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0))]
        nut(chi[o.data.name], o.get('kind', 'static'), o.matrix_world, **e)
    from mathutils import Matrix
    for g, ds in gom.items():
        V, T, n = [], [], 0
        for o in ds:
            v, t = L[o.data.name]
            m = np.array(o.matrix_world)
            V.append(v @ m[:3, :3].T + m[:3, 3])
            if np.linalg.det(m[:3, :3]) < 0:
                t = t[:, ::-1]
            T.append(t + n)
            n += len(v)
        nut(them(g, np.vstack(V), np.vstack(T)), 'static', Matrix(), name=g)
    tong = sum(M[n['mesh']]['triangles'] for n in NO)
    print('tam giác vẽ ra', tong, '| lưu', sum(m['triangles'] for m in M), '| lưới', len(M), '| nút', len(NO), '| mesh.bin', len(buf) // 1024, 'KB')
    print('  nhiều nhất:', ', '.join(f'{t} {n}' for n, t in sorted(so_vat, reverse=True)[:26]))
    if chi_dem:
        return
    os.makedirs(ra, exist_ok=True)
    def ghi(ten, b):
        with open(os.path.join(ra, ten + '.tam'), 'wb') as f:
            f.write(b)
        os.replace(os.path.join(ra, ten + '.tam'), os.path.join(ra, ten))
    ghi('mesh.bin', bytes(buf))
    ghi('scene.json', json.dumps(dict(units='m', up='Z', meshes=M, nodes=NO), ensure_ascii=False, separators=(',', ':')).encode())


CO = dict(d=[2240, 1400], m=[1080, 1920], fill=[1280, 960])


def views(ra):
    """views.json theo các tệp đang có."""
    from PIL import Image
    V = []
    for bo in ('d', 'm', 'fill'):
        for i in range(DM.so_goc(bo)):
            ten = f'{bo}-{i:02d}'
            L = [f'views/{ten}-{c}.webp' for c in 'ab']
            co = [os.path.join(ra, f) for f in L]
            xong = all(os.path.exists(p) for p in co)
            eye, look, fov = DM.goc_may(bo, i)
            e = dict(name=ten, set=bo, ready=xong, fovX=fov, size=list(Image.open(co[0]).size) if xong else CO[bo], eye=list(eye), look=list(look))
            e['p'] = None if bo == 'fill' else DM.MOC[bo][i][0]           # hình bù không nằm trên đường máy
            e['layers'] = L
            V.append(e)
    dong = ',\n'.join('  ' + json.dumps(v, ensure_ascii=False) for v in V)
    dau = json.dumps(dict(exposure=[E_A, E_B], screen=1.0), ensure_ascii=False)[1:-1]
    s = '{\n ' + dau + ',\n "views": [\n' + dong + '\n ]\n}\n'
    json.loads(s)
    t = os.path.join(ra, 'views.json')
    open(t + '.tam', 'w', encoding='utf8').write(s)
    os.replace(t + '.tam', t)
    os.makedirs(os.path.join(ra, 'check'), exist_ok=True)
    t = os.path.join(ra, 'check', 'that.json')
    L = [dict(zip(('eye', 'look', 'fovX'), DM.goc_may('that', i)), name=f'that-{i:02d}', giua='d-%02d và d-%02d' % DM.THAT[i][:2]) for i in range(len(DM.THAT))]
    json.dump(L, open(t + '.tam', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    os.replace(t + '.tam', t)
    print('views.json', sum(v['ready'] for v in V), '/', len(V), 'góc đã có hình')


if __name__ == '__main__':
    ds = [a for a in sys.argv[1:] if not a.startswith('--')]
    ra = ds[0] if ds else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
    if '--dem' in sys.argv:
        xuat(ra, True)
        sys.exit()
    if '--chi-views' not in sys.argv:
        xuat(ra)
    views(ra)
