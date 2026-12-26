# -*- coding: utf-8 -*-
"""Xuất khối đúng y khối đã dựng hình: out/mesh.bin, out/scene.json, out/views.json.
  python xuat.py <thư-mục-out>
Vị trí uint16 x3 theo hộp min..max từng lưới, chỉ số u16 hoặc u32, little endian. Toạ độ: mét, X phải, Y vào trong, Z lên."""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import canh, dung

RIENG = ('ke', 'tuong', 'tuong-trai', 'tuong-phai', 'san', 'tran', 'len-chan')   # không gộp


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
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    t = t[ok]
    p = lo + q / 65535. * d
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    t = t[np.linalg.norm(n, axis=1) > 1e-12]
    return q, t, lo, hi


def xuat(ra, cac_tram=range(8)):
    canh.dung_canh(cac_tram, sang=False)
    M, NO, buf = [], [], bytearray()
    chi = {}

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
    gom = {}
    for o in obs:
        k = o.get('kind', 'static')
        lap = dem[o.data.name] > 1
        if k == 'static' and not lap and o.name not in RIENG and 'tram' in o.keys():
            gom.setdefault(int(o['tram']), []).append(o)
            continue
        if o.data.name not in chi:
            chi[o.data.name] = them(o.data.name if lap else o.name, *lay(o.data))
        e = dict(name=o.name)
        if 'tram' in o.keys():
            e['station'] = int(o['tram'])
        nut(chi[o.data.name], k, o.matrix_world, **e)
    from mathutils import Matrix
    for k, L in sorted(gom.items()):
        V, T, n = [], [], 0
        goc = np.array([2. * k + .44, -.22, .95])       # gốc riêng từng trạm để lượng tử mịn
        for o in L:
            v, t = lay(o.data)
            m = np.array(o.matrix_world)
            V.append(v @ m[:3, :3].T + m[:3, 3] - goc)
            if np.linalg.det(m[:3, :3]) < 0:
                t = t[:, ::-1]
            T.append(t + n)
            n += len(v)
        i = them(f'tram-{k}', np.vstack(V), np.vstack(T))
        nut(i, 'static', Matrix.Translation(goc), name=f'tram-{k}', station=k)
    tong = sum(M[n['mesh']]['triangles'] for n in NO)
    # đồ vật không được cắm vào tường hay lún xuống kệ, và phải nằm trong ô 2k+0,02 .. 2k+0,86, thấp hơn 1,62
    for o in obs:
        if 'tram' not in o.keys():
            continue
        v, _ = lay(o.data)
        m = np.array(o.matrix_world)
        v = v @ m[:3, :3].T + m[:3, 3]
        k = int(o['tram'])
        a, b = v.min(0), v.max(0)
        if b[1] > .0005 or (a[2] < .9493 and o.name not in ('kep-chu-c', 'can-man')) or a[0] < 2 * k + .02 or b[0] > 2 * k + .86 or b[2] > 1.62:
            print('  VỊ TRÍ SAI', o.name, 'x %.3f..%.3f y ..%.4f z %.4f..%.3f' % (a[0] - 2 * k, b[0] - 2 * k, b[1], a[2], b[2]))
    os.makedirs(ra, exist_ok=True)
    def ghi(ten, b):
        with open(os.path.join(ra, ten + '.tam'), 'wb') as f:
            f.write(b)
        os.replace(os.path.join(ra, ten + '.tam'), os.path.join(ra, ten))
    ghi('mesh.bin', bytes(buf))
    ghi('scene.json', json.dumps(dict(units='m', up='Z', meshes=M, nodes=NO), ensure_ascii=False, separators=(',', ':')).encode())
    print('tam giác vẽ ra', tong, '| tam giác lưu', sum(m['triangles'] for m in M), '| lưới', len(M), '| nút', len(NO), '| mesh.bin', len(buf) // 1024, 'KB')
    for m, n in sorted(((m['triangles'], m['name']) for m in M), reverse=True)[:14]:
        print('  ', n, m)
    return tong


def views(ra):
    """views.json theo các tệp đang có."""
    from PIL import Image
    V = []
    for i, x in enumerate(dung.MOC):
        f = f'views/d-{i:02d}.webp'
        p = os.path.join(ra, f)
        co = list(Image.open(p).size) if os.path.exists(p) else [2048, 2304]
        e, l = dung.mat_may(i)
        V.append(dict(file=f, set='d', ready=os.path.exists(p), fovX=46, size=co, eye=list(e), look=list(l)))
    bu = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')
    if os.path.exists(bu):
        for i, c in enumerate(json.load(open(bu))):
            f = f'views/fill-{i:02d}.webp'
            p = os.path.join(ra, f)
            V.append(dict(file=f, set='fill', ready=os.path.exists(p), fovX=60, size=list(Image.open(p).size) if os.path.exists(p) else [1600, 1600], eye=c['eye'], look=c['look']))
    a, b = dung.MOC[0], dung.MOC[-1]
    xs = [a] + [2. * k for k in range(8)] + [b]
    K = [dict(p=round((x - a) / (b - a), 5), eye=[x, -2.3, 1.45], look=[x, 0., 1.45], **({'station': int(x / 2)} if x in [2. * k for k in range(8)] else {})) for x in xs]
    s = json.dumps(dict(views=V, path=dict(keys=K)), ensure_ascii=False, indent=1)
    t = os.path.join(ra, 'views.json')
    open(t + '.tam', 'w').write(s)
    os.replace(t + '.tam', t)
    print('views.json', sum(v['ready'] for v in V), '/', len(V), 'hình đã có')


if __name__ == '__main__':
    ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
    if '--chi-views' not in sys.argv:
        xuat(ra)
    views(ra)
