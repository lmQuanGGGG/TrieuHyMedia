# -*- coding: utf-8 -*-
"""Xuất khối giao cho trang: out/mesh.bin, out/scene.json, out/views.json.   python xuat.py <thư-mục-out> [--chi-views]
Vị trí uint16 x3 theo hộp min..max từng lưới, chỉ số u16 hoặc u32, little endian; mét, X phải, Y vào trong, Z lên.
Khối giao là bản nhẹ của đúng khối đã dựng hình: phần `giu` để nguyên, phần `giam` được giảm lưới tới khi lệch quá SAI mét."""
import sys, os, json, hashlib, pickle, subprocess, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D_ = os.path.dirname(os.path.abspath(__file__)); TEX = os.environ.get('TEX', '/tmp/tex'); KHO = os.path.join(TEX, 'nhe'); BAN = 'v3'
import numpy as np
import luoi_giao
SAI = .0026


def han(V, T, b=1e-5):
    """Hàn đỉnh trùng, bỏ tam giác suy biến và trùng."""
    k = np.round(V / b).astype(np.int64); _, i0, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); T = inv.reshape(-1)[T]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return V[i0], T[ok]
def giam_luoi(V, T, sai):
    """Gộp cạnh tới khi lệch quá `sai` (đo hai chiều)."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, T = han(V, T); n = len(T)
    if n < 24: return V, T
    me = bpy.data.meshes.new('g'); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('g', 'DECIMATE'); goc = BVHTree.FromPolygons(V.tolist(), T.tolist()); r = np.random.default_rng(1); Pm = V if len(V) < 1800 else V[r.choice(len(V), 1800, False)]
    def thu(q):
        m.ratio = q; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); x = e.to_mesh(); x.calc_loop_triangles(); v = np.empty(len(x.vertices) * 3, np.float32); x.vertices.foreach_get('co', v); t = np.empty(len(x.loop_triangles) * 3, np.int32); x.loop_triangles.foreach_get('vertices', t); e.to_mesh_clear(); v, t = v.reshape(-1, 3).astype(float), t.reshape(-1, 3)
        if len(t) < 4: return None, 9.
        b = BVHTree.FromPolygons(v.tolist(), t.tolist()); f = v[t]; K = np.concatenate([f.mean(1), (f[:, 0] + f[:, 1]) / 2, (f[:, 1] + f[:, 2]) / 2, (f[:, 2] + f[:, 0]) / 2]); K = K if len(K) < 2400 else K[r.choice(len(K), 2400, False)]
        a = np.array([b.find_nearest(Vector(p))[3] for p in Pm]); c = np.array([goc.find_nearest(Vector(p))[3] for p in K]); return (v, t), max(np.percentile(a, 99.3), np.percentile(c, 99.3))
    lo, hi = np.log(max(6 / n, .004)), 0.; tot = (V, T)
    for _ in range(7):
        g = (lo + hi) / 2; k, s = thu(float(np.exp(g)))
        if k is not None and s <= sai: tot, hi = k, g
        else: lo = g
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return tot
def khoa(V, T, s): h = hashlib.sha1(BAN.encode()); h.update(np.round(V, 6).astype('<f4').tobytes()); h.update(np.asarray(T, '<i4').tobytes()); h.update(b'%g' % s); return h.hexdigest()[:20]
def tho(tep, k, n):
    """Tiến trình thợ: giảm lưới các mục k, k+n, ..."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(KHO, exist_ok=True)
    for V, T, s, h in pickle.load(open(tep, 'rb'))[k::n]:
        p = os.path.join(KHO, h + '.npz'); v, t = giam_luoi(V, T, s); np.savez(p + '.tam.npz', v=v, t=t); os.replace(p + '.tam.npz', p)


def don(v, t):
    """Lượng tử uint16, gộp đỉnh trùng, bỏ tam giác suy biến."""
    lo, hi = v.min(0), v.max(0); d = np.where(hi - lo > 1e-9, hi - lo, 1); q = np.round((v - lo) / d * 65535).astype(np.uint16); k = q[:, 0].astype(np.uint64) << 32 | q[:, 1].astype(np.uint64) << 16 | q[:, 2].astype(np.uint64)
    u, i0, inv = np.unique(k, return_index=True, return_inverse=True); q, t = q[i0], inv.reshape(-1)[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; p = lo + q / 65535. * d; n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); t = t[np.linalg.norm(n, axis=1) > 1e-10]
    a = np.sort(t, 1); _, j = np.unique(np.concatenate([a, t], 1), axis=0, return_index=True); return q, t[np.sort(j)], lo, hi
def vung(c, r):
    """Tên vùng để gộp các món đơn lẻ."""
    x, y, z = c
    if r > 30: return None
    if z > 3.25 and y > -.7 and x > .9: return 'tang-tren-trai' if x < 5.3 else 'tang-tren-phai'
    if y < -5.5: return 'san-truoc'
    if y < -1.45 or (y < -.6 and x > 1.1) or x > 9.05: return 'vuon-trai' if x < -1. else 'vuon-phai'
    if x < 1.13: return 'quan-trai' if x < -3.5 else 'quan-phai'
    return 'hanh-lang' if x < 3.4 else 'van-phong'
def bot(ten, la):
    """Sai số cho phép khi giảm lưới (mét): đồ sát đường máy chặt hơn, vỏ cây sần và gối mềm nới hơn, luôn dưới 4 mm."""
    if ten.startswith('den-chao'): return .0005          # thành chụp đèn dày hơn 1 mm: lệch nhiều hơn thì sơn đen mặt ngoài lòi qua lòng trắng
    if ten.startswith('cay-') or 'goi' in ten or ten == 'san-sofa': return .0036
    if ten.startswith(('san-ghe', 'tren-ghe-banh', 'vp-sofa')): return .0031
    return .0024 if ten.startswith(('quan-ghe', 'quan-nem', 'tren-ghe', 'vp-ghe')) else .0028


def lay_nhe(C):
    """Khối nhẹ của từng món: danh sách (món, V, T)."""
    viec, R = [], []
    for m in C.mon:
        if not m['xuat'] or m['loai'] == 'troi': continue
        for k in ('giu', 'giam'):
            if m[k] is None: continue
            la = any(p.m.startswith(('la-', 'cuong')) for p in m['phan']); V, T = m[k]; n = len(T); ep = k == 'giam' or (not la and n > 160)
            if ep: s = bot(m['ten'], la); h = khoa(V, T, s); viec.append((V, T, s, h)); R.append((m, None, None, h))
            else: R.append((m, V, T, None))
    thieu = {h: (V, T, s, h) for V, T, s, h in viec if not os.path.exists(os.path.join(KHO, h + '.npz'))}; L = sorted(thieu.values(), key=lambda q: -len(q[1]))
    if L:
        t = time.time(); f = tempfile.NamedTemporaryFile(suffix='.pkl', delete=False); pickle.dump(L, f); f.close(); n = min(4, len(L)); P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--tho', f.name, str(i), str(n)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for i in range(n)]
        for p in P:
            e = p.communicate()[1]
            if p.returncode: raise SystemExit(e.decode()[-2000:])
        os.remove(f.name); print('giảm lưới %d món, %.0fs' % (len(L), time.time() - t), flush=True)
    ra = {}
    for m, V, T, h in R:
        if h: z = np.load(os.path.join(KHO, h + '.npz')); V, T = z['v'], z['t']
        if len(T): ra.setdefault(id(m), (m, []))[1].append((V, T))
    return [(m, np.concatenate([v for v, _ in L]), np.concatenate([t + o for (_, t), o in zip(L, np.cumsum([0] + [len(v) for v, _ in L]))])) for m, L in ra.values()]
def xuat(ra, C=None):
    if C is None: import nha; C = nha.dung_canh(False)
    M, NO, buf, thua = [], [], bytearray(), []
    def them(ten, v, t):
        q, t, lo, hi = don(v, t)
        while len(buf) % 4: buf.append(0)
        a = len(buf); buf.extend(q.astype('<u2').tobytes())
        while len(buf) % 4: buf.append(0)
        b = len(buf); kieu = 'u16' if len(q) <= 65535 else 'u32'; buf.extend(t.astype('<u2' if kieu == 'u16' else '<u4').tobytes()); M.append(dict(name=ten, vertices=len(q), triangles=len(t), position=a, index=b, indexType=kieu, min=[round(float(x), 6) for x in lo], max=[round(float(x), 6) for x in hi])); return len(M) - 1
    def nut(i, loai, mat, **k): NO.append(dict(mesh=i, kind=loai, matrix=[round(float(mat[r][c]), 7) for c in range(4) for r in range(4)], **k))
    gom = {}; tung = []
    for m, V, T in lay_nhe(C):
        tung.append((len(T) * len(m['M']), len(m['M']), m['ten'])); loai = {'kinh': 'glass', 'tv': 'tv'}.get(m['loai'], 'static')
        if m['ten'] == 'kinh-tren': loai = 'static'          # vách kính mặt tiền tầng trên: từ sân chỉ thấy trời soi, nên cho hình chiếu thẳng lên tấm kính, không để lọt vào đồ phía sau
        if loai == 'static' and len(m['M']) == 1:
            W = V @ m['M'][0][:3, :3].T + m['M'][0][:3, 3]; a, b = W.min(0), W.max(0); v = vung((a + b) / 2, (b - a).max()) if not (m['ten'].startswith(('dat', 'san-', 'nha-xa', 'rao', 'tuong', 'kinh-tren')) or m['ten'] in luoi_giao.THAM) or m['ten'].startswith(('san-sofa', 'san-do', 'san-ban', 'san-binh')) else None
            if v: gom.setdefault(v, []).append((W, T)); continue
            i = them(m['ten'], W, T); nut(i, 'static', np.eye(4), name=m['ten']); continue
        if loai == 'glass': gom.setdefault('kinh', []).append((V @ m['M'][0][:3, :3].T + m['M'][0][:3, 3], T)); continue
        i = them(m['ten'], V, T)
        for k, A in enumerate(m['M']): nut(i, loai, A, name=m['ten'] + ('-%02d' % k if len(m['M']) > 1 else ''), **(dict(corners=[[round(float(x), 4) for x in g] for g in m['them']['goc4']]) if loai == 'tv' else {}))
    for v, L in sorted(gom.items()):
        o = np.cumsum([0] + [len(w) for w, _ in L]); i = them(v, np.concatenate([w for w, _ in L]), np.concatenate([t + o[k] for k, (_, t) in enumerate(L)])); nut(i, 'glass' if v == 'kinh' else 'static', np.eye(4), name=v)
    # vòm trời thưa hơn: nửa cầu bán kính 70 m, không ai thấy cạnh
    m = [m for m in C.mon if m['loai'] == 'troi'][0]; i = them('troi', m['phan'][0].V, m['phan'][0].T); nut(i, 'static', np.eye(4), name='troi')
    tong = sum(M[n['mesh']]['triangles'] for n in NO); os.makedirs(ra, exist_ok=True)
    def ghi(ten, b):
        with open(os.path.join(ra, ten + '.tam'), 'wb') as f: f.write(b)
        os.replace(os.path.join(ra, ten + '.tam'), os.path.join(ra, ten))
    ghi('mesh.bin', bytes(buf)); ghi('scene.json', json.dumps(dict(units='m', up='Z', meshes=M, nodes=NO), ensure_ascii=False, separators=(',', ':')).encode())
    print('tam giác vẽ ra', tong, '| tam giác lưu', sum(m['triangles'] for m in M), '| lưới', len(M), '| nút', len(NO), '| mesh.bin %.2f MB' % (len(buf) / 1e6), '' if tong < 260000 and len(buf) < 2.5e6 else '  QUÁ NGÂN SÁCH'); tung.sort(reverse=True); print(' | '.join('%s x%d %d' % (t, n, k) for k, n, t in tung[:60])); return tong


def views(ra):
    """views.json theo các tệp đang có."""
    from PIL import Image
    import duong
    E = float(os.environ.get('PHOI', '1.0')); V = []
    def mot(bo, ten, i, co, p=None):
        f = 'views/%s-%02d.webp' % (ten, i); q = os.path.join(ra, f); c = os.path.exists(q); e, l, g = duong.hinh(bo, i); d = dict(file=f, set=ten, ready=c, fovX=g, size=list(Image.open(q).size) if c else list(co), eye=[round(float(x), 4) for x in e], look=[round(float(x), 4) for x in l])
        if p is not None: d['p'] = p
        V.append(d)
    for i, p in enumerate(duong.P_): mot('d', 'd', i, (1600, 1000), p)
    for i, p in enumerate(duong.P_): mot('m', 'm', i, (900, 1600), p)
    if os.path.exists(duong.BU):
        T_ = np.linspace(0, 1, 201); Q = np.array([[duong.tai(b, t)[0] for t in T_] for b in 'dm'])          # p của hình bù: tiến độ gần chỗ đặt máy nhất, để trang xếp thứ tự tải
        for i, c in enumerate(json.load(open(duong.BU))): mot('fill', 'fill', i, (1280, 960), round(float(T_[np.linalg.norm(Q - np.array(c['eye'], float), axis=2).min(0).argmin()]), 3))
    def duong_(bo): q = [duong.tai(bo, s) for s in np.linspace(0, 1, 201)]; return [[round(float(s), 4)] + [round(float(v), 4) for v in (*e, *l)] for s, (e, l) in zip(np.linspace(0, 1, 201), q)]
    moc = lambda B: [dict(p=p, eye=[round(float(v), 4) for v in e], look=[round(float(v), 4) for v in l]) for p, (e, l) in zip(duong.P_, B)]
    path = dict(kind='pchip', note='đường cong đơn điệu từng trục (PCHIP) qua mọi mốc theo p; samples: [p, mắt x y z, nhìn x y z]', stops=[duong.P_[i] for i in duong.DUNG], keys=moc(duong.D), keys_m=moc(duong.M), samples=dict(d=duong_('d'), m=duong_('m')))
    s = json.dumps(dict(exposure=E, encoding='y = clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14), 0, 1) ** (1/2.2), c = tuyen_tinh * exposure', views=V, path=path), ensure_ascii=False, separators=(',', ':')).replace('{"file"', '\n{"file"').replace('"path"', '\n"path"'); t = os.path.join(ra, 'views.json'); open(t + '.tam', 'w').write(s); os.replace(t + '.tam', t); print('views.json', sum(v['ready'] for v in V), '/', len(V), 'hình đã có')


if __name__ == '__main__':
    if '--tho' in sys.argv: i = sys.argv.index('--tho'); tho(sys.argv[i + 1], int(sys.argv[i + 2]), int(sys.argv[i + 3])); sys.exit()
    ra = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(D_, '..', 'out'))
    if '--chi-views' not in sys.argv: import bpy; xuat(ra)
    views(ra)
