# -*- coding: utf-8 -*-
"""Cân màu hình bù cho hợp với hình chính quanh nó.   python can_mau.py <kho> <out> fill-04 fill-18:.39 fill-15:.39:trong …

Hình bù chỉ lộ ra ở chỗ hình chính bị che, nên mảng lộ ra phải hợp với mặt xung quanh, mà mặt xung quanh thì người xem đang thấy trong hình chính. Cùng một mặt bàn
nhìn từ góc khác thì vệt đèn nằm chỗ khác, để nguyên là hiện bóng ma hình chậu cây, hình lá trên mặt bàn. Cách làm: chỗ nào hình chính cũng thấy thì đo phần lệch
giữa hai hình, làm mượt trong phạm vi một mặt phẳng của một vật, lan sang chỗ hình chính không thấy, rồi cộng vào hình bù. Vân và bóng đổ giữ nguyên, chỉ phần sáng tối
loang rộng là đổi. Số sau dấu hai chấm là tiến độ lấy làm chuẩn, thường là mốc dừng gần đó; không ghi thì theo `p` của chính hình bù.
Thêm `:trong` ở cuối thì chừa ra những mặt nhìn qua kính (tấm 15: cảnh ngoài sân lẫn bóng màn hình soi trên cửa kính, đem so chỉ làm hỏng).
Đọc bản gốc trong <kho> (kết quả dung.py), không đọc hình đã nén, nên chạy lại bao nhiêu lần cũng ra như nhau."""
import sys, os, json, glob, time, importlib.util
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_)
VONG = (10, 24, 60, 150, 400)           # bán kính làm mượt, điểm ảnh, từ gần ra xa
TRAN = 50                               # không cộng quá chừng này (/255)
KHO, O = sys.argv[1], os.path.abspath(sys.argv[2])
sp = importlib.util.spec_from_file_location('chk', os.path.join(D_, '..', 'out', 'check.py')); K = importlib.util.module_from_spec(sp); sys.modules['chk'] = K; sp.loader.exec_module(K); K.O = O


def goc(ten):
    """Hình bù gốc trong kho, đã mã hoá màu, thang 0..255, chưa làm tròn."""
    import canh
    s, w = 0, 0
    for f in sorted(glob.glob(os.path.join(glob.escape(KHO), ten + '.h*.npz'))):
        z = np.load(f); m = float(z['mau']); s = s + z['c'].astype(np.float32) * m; w += m
    return canh.ma_hoa(s / w, 1.) * 255


def kinh_trong():
    """Khối kính trong (trang không vẽ, doc_khoi bỏ ra), để biết mặt nào đang nhìn qua kính."""
    S = json.load(open(os.path.join(O, 'scene.json'))); B = np.fromfile(os.path.join(O, 'mesh.bin'), np.uint8); V, T, n = [], [], 0
    for d in S['nodes']:
        if d['kind'] != 'glass': continue
        m = S['meshes'][d['mesh']]; c = 2 if m['indexType'] == 'u16' else 4; A = np.array(d['matrix']).reshape(4, 4).T; lo, hi = np.array(m['min']), np.array(m['max'])
        v = lo + B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3) / 65535. * (hi - lo)
        V.append(v @ A[:3, :3].T + A[:3, 3]); T.append(B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64) + n); n += len(v)
    return np.vstack(V), np.vstack(T)


def mo(A, s):
    """Làm mượt bán kính s; bán kính lớn thì làm trên ảnh thu nhỏ cho nhanh."""
    k = max(1, min(int(s / 6), min(A.shape[:2]) // 3))
    if k == 1: return cv2.GaussianBlur(A, (0, 0), s)
    B = cv2.GaussianBlur(cv2.resize(A, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), (0, 0), s / k)
    return cv2.resize(B, A.shape[1::-1], interpolation=cv2.INTER_LINEAR)


def mot(q):
    ten, chuan, trong = q; t0 = time.time(); G = K.nap(); V, T, VW = G['V'], G['T'], {v['file'][6:-5]: v for v in G['J']['views']}; v = VW[ten]; F = goc(ten); H, W = F.shape[:2]
    m = K.May(v['eye'], v['look'], v['fovX'], W, H); y, x, P, tri = K.diem_nhin(V, T, m); t = tri[y, x]; N = K.phap_tuyen(V, T, t); phia = np.sign(((m.e - P) * N).sum(1)); chuan = v['p'] if chuan is None else chuan
    # màu người xem thấy quanh tiến độ chuẩn: hình của mốc gần nhất ở cả hai khung, các mốc kế bên chỉ đỡ phía sau
    D = {n: (.004 / (abs(u['p'] - chuan) + .004)) ** 1.5 for n, u in VW.items() if u['set'] != 'fill'}; g1 = max(D.values()); gom, tong = np.zeros((len(P), 3)), np.zeros(len(P))
    for n, g in D.items():
        if g < .004 * g1: continue
        u = VW[n]; im = Image.open(os.path.join(O, u['file'])).convert('RGB'); w = 1280 if im.width > im.height else 800; h = round(w * im.height / im.width); a = K.May(u['eye'], u['look'], u['fovX'], w, h)
        c = np.nonzero(((a.e - P) * N).sum(1) * phia > 0)[0]; s, sx, sy = K.nhin_thay(P[c], N[c], a, K.to_sau(V, T, a)[0], r_khung=0); s = np.where(s > .5, s, 0) * g / g1 * np.minimum(K.do_ro(a.e - P[c], N[c]) / (.3 * K.do_ro(m.e - P[c], N[c])), 1) ** 2
        k = np.nonzero(s > 1e-3)[0]; c, s = c[k], s[k]; gom[c] += s[:, None] * K.lay_mau(np.asarray(im.resize((w, h), Image.LANCZOS), np.float32), sx[k], sy[k]); tong[c] += s
    co, lech = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32); c = tong > 0; co[y, x] = np.minimum(tong, 1); lech[y[c], x[c]] = gom[c] / tong[c, None] - F[y[c], x[c]]
    qua = K.to_sau(*kinh_trong(), m)[0][y, x] * ((P - m.e) @ m.f - .02) > 1 if trong else np.zeros(len(P), bool); co[y[qua], x[qua]] = 0
    # mỗi mặt một nhãn: cùng vật, cùng hướng, cùng mặt phẳng
    hn = np.round(N * 4).astype(np.int64) + 4; khoa = G['K'][t].astype(np.int64) * 10 ** 9 + (hn @ [81, 9, 1]) * 10 ** 5 + np.round((P * N).sum(1) / .04).astype(np.int64) + 3000
    L = np.unique(khoa, return_inverse=True)[1].reshape(-1); nhan = np.full((H, W), -1, np.int64); nhan[y, x] = np.where(qua, -1, L); so = np.bincount(L[~qua], minlength=1); cong = np.zeros_like(F); mat = 0
    for a in np.nonzero(so >= 600)[0]:
        M = nhan == a; c = co * M
        if c.sum() < 60: continue
        j, i = np.nonzero(M); o = np.s_[max(j.min() - 4, 0):j.max() + 5, max(i.min() - 4, 0):i.max() + 5]; M, c, l = M[o].astype(np.float32), c[o], lech[o]; ra, con = np.zeros_like(l), np.ones_like(c)
        for r in VONG:                                        # quanh đó đủ chỗ đo được thì dừng, chưa đủ thì lấy rộng ra
            r = min(r, max(c.shape) / 2.); s = mo(c, r); du = np.clip(s / (mo(M, r) + 1e-6) / .35, 0, 1); ra += (con * du)[..., None] * mo(l * c[..., None], r) / np.maximum(s, 1e-6)[..., None]; con *= 1 - du
        cong[o] += ra * M[..., None]; mat += 1
    cong = np.clip(cong, -TRAN, TRAN); import canh; canh.ghi_webp(np.clip(F + cong, 0, 255) / 255, os.path.join(O, v['file']), 89); c = co > .2
    return '%s theo p = %.3f: hình chính thấy chung %.0f%%, cân %d mặt, lệch %.1f còn %.1f /255, %.0f giây' % (ten, chuan, 100 * (co > .02).mean(), mat, np.abs(lech[c]).mean(), np.abs((lech - cong)[c]).mean(), time.time() - t0)


if __name__ == '__main__':
    L = [(a.split(':')[0], float(a.split(':')[1]) if ':' in a else None, a.endswith(':trong')) for a in sys.argv[3:]]
    with Pool(min(4, len(L))) as p:
        for r in p.imap(mot, L, chunksize=1): print(r, flush=True)
