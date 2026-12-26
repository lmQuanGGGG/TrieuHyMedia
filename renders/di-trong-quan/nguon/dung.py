# -*- coding: utf-8 -*-
"""Dựng hình.  python dung.py --ra <thư-mục> --bo d --so 0 6 11 --co 640 400 --mau 24   (tệp .webp đã mã hoá màu; thêm --exr để giữ bản tuyến tính)"""
import sys, os, time, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import canh, duong, nha
E0 = float(os.environ.get('PHOI', '1.0'))
def da_xong(dich, co):
    """Đã có đúng cỡ, hoặc tiến trình khác còn sống đang dựng."""
    from PIL import Image
    import glob
    for p in glob.glob(glob.escape(dich) + '.*.dang.exr'):
        try: os.kill(int(p.split('.')[-3]), 0); return True
        except (OSError, ValueError): pass
    try: return Image.open(dich).size == tuple(co)
    except OSError: return False
def bot_bong(ten):
    """Bỏ lớp dầu bóng của vài vật liệu, chỉ dùng cho hình bù: bóng đèn soi trên mặt bàn của tấm chúc xuống không thuộc góc nhìn nào của đường máy."""
    for t in ten:
        nt = bpy.data.materials[t].node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); r = b.inputs['Roughness']; b.inputs['Coat Weight'].default_value = 0; b.inputs['Specular IOR Level'].default_value *= .5
        m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MAXIMUM'; m.inputs[1].default_value = .85; m.inputs[0].default_value = r.default_value
        if r.is_linked: nt.links.new(r.links[0].from_socket, m.inputs[0])
        nt.links.new(m.outputs[0], r)
def gop(kho, ten, dich, co, phoi, q):
    """Trung bình mọi lượt đã có của một hình (mỗi lượt một hạt ngẫu nhiên khác, đã khử hạt), mã hoá, thu về `co`, ghi WebP."""
    import glob, cv2
    s = None; w = n = 0
    for p in sorted(glob.glob(os.path.join(glob.escape(kho), ten + '.h*.npz'))):
        if p.endswith('.tam.npz'): continue
        z = np.load(p); m = float(z['mau']); x = z['c'].astype(np.float32)
        if s is not None and x.shape != s.shape: continue
        s = x * m if s is None else s + x * m; w += m; n += 1
    y = canh.ma_hoa(s / w, phoi)
    if tuple(co) != y.shape[1::-1]: y = np.clip(cv2.resize(y, tuple(co), interpolation=cv2.INTER_AREA), 0, 1)
    canh.ghi_webp(y, dich, q); return w, n
if __name__ == '__main__':
    A = argparse.ArgumentParser(); a = A.add_argument
    a('--ra', default='.'); a('--bo', default='d'); a('--so', type=int, nargs='*'); a('--may', type=float, nargs='*', help='mắt(3) điểm nhìn(3) góc, lặp lại'); a('--ten', nargs='*'); a('--co', type=int, nargs=2, default=(640, 400)); a('--mau', type=int, default=24); a('--nguong', type=float, default=.03); a('--it', type=int, default=12); a('--luong', type=int, default=0); a('--cat', type=float, nargs=4); a('--duoi', default='webp'); a('--exr', action='store_true'); a('--bo-qua', action='store_true'); a('--phoi', type=float, default=E0); a('--q', type=int, default=89); a('--khong-khu', action='store_true'); a('--kho', help='thư mục giữ lượt dựng còn hạt để cộng dồn'); a('--hat', type=int, default=3); a('--co-ra', type=int, nargs=2); a('--giua', type=float, nargs='*', help='góc giữa mốc theo tiến độ p, để check.py so: ghi that-<bộ>-<p>.webp và goc.json')
    a('--mo', nargs='*', default=[], help='vật liệu bớt bóng, chỉ cho hình bù (fill-19: go-oc-cho)')
    a('--chenh', action='store_true', help='chỉ dựng phần sáng chênh do đổi sắc đèn, cộng vào các lượt đã có trong --kho')
    a = A.parse_args(); t = time.time(); C = nha.dung_canh(); C.lap(); C.troi(); bot_bong(a.mo); C.chi_chenh() if a.chenh else None; canh.cai_dat(*a.co, a.mau, a.nguong, a.luong, a.it, not a.khong_khu); print('dựng khối %.1fs, %d vật' % (time.time() - t, len(C.ob)), flush=True); os.makedirs(a.ra, exist_ok=True)
    V = [('%s-%02d' % (a.bo, i), *duong.hinh(a.bo, i)) for i in a.so or []] + [((a.ten or [])[k] if a.ten and k < len(a.ten) else 'x%d' % k, a.may[7 * k:7 * k + 3], a.may[7 * k + 3:7 * k + 6], a.may[7 * k + 6]) for k in range(len(a.may or []) // 7)]
    if a.giua:
        fx = duong.FOV_D if a.bo == 'd' else duong.FOV_M; g = os.path.join(a.ra, 'goc.json'); J = {x['ten']: x for x in (json.load(open(g)) if os.path.exists(g) else [])}
        for p in a.giua:
            e, l = duong.tai(a.bo, p); ten = '%s-%03d' % (a.bo, round(p * 1000)); V.append(('that-' + ten, e, l, fx)); J[ten] = dict(ten=ten, file='check/that-%s.webp' % ten, set=a.bo, eye=[round(float(x), 4) for x in e], look=[round(float(x), 4) for x in l], fovX=fx, p=p)
        json.dump(sorted(J.values(), key=lambda x: (x['set'], x['p'])), open(g, 'w'), indent=0)
    if a.kho:
        os.makedirs(a.kho, exist_ok=True); bpy.context.scene.cycles.seed = a.hat
        for ten, e, l, f in V:
            p = os.path.join(a.kho, '%s.h%d.npz' % (ten, a.hat)); khoa = p + '.dang'
            if a.chenh:
                if not os.path.exists(p) or 'chenh' in np.load(p): continue
                try: os.close(os.open(khoa, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                t = time.time(); z = np.load(p); A_ = z['c'].astype(np.float32); canh.cai_dat(A_.shape[1], A_.shape[0], a.mau, a.nguong, a.luong, a.it, True); tam = '%s/%s.%d.exr' % (a.kho, ten, os.getpid()); c = np.maximum(canh.dung_tuyen_tinh(e, l, f, tam), 0)
                np.savez(p + '.tam.npz', c=np.minimum(A_ + c, 60000).astype(np.float16), mau=z['mau'], chenh=1); os.replace(p + '.tam.npz', p); os.remove(tam); os.remove(khoa); gop(a.kho, ten, os.path.join(a.ra, ten + '.' + a.duoi), a.co_ra or (A_.shape[1], A_.shape[0]), a.phoi, a.q)
                print('%s chênh %.0fs  tb %.4f' % (ten, time.time() - t, c.mean()), flush=True); continue
            if os.path.exists(p): continue
            try: os.close(os.open(khoa, os.O_CREAT | os.O_EXCL))      # tiến trình kia đang dựng hình này
            except FileExistsError: continue
            t = time.time(); tam = '%s/%s.%d.exr' % (a.kho, ten, os.getpid()); c = canh.dung_tuyen_tinh(e, l, f, tam); np.savez(p + '.tam.npz', c=np.minimum(c, 60000).astype(np.float16), mau=a.mau); os.replace(p + '.tam.npz', p); os.remove(tam); os.remove(khoa); w, k = gop(a.kho, ten, os.path.join(a.ra, ten + '.' + a.duoi), a.co_ra or a.co, a.phoi, a.q)
            print('%s %s hạt %d %.0fs, cộng %d lượt %d mẫu  tb %.3f  p95 %.3f' % (ten, c.shape[1::-1], a.hat, time.time() - t, k, w, c.mean(), np.percentile(c, 95)), flush=True)
        sys.exit()
    for ten, e, l, f in V:
        d = os.path.join(a.ra, ten + '.' + a.duoi)
        if a.bo_qua and da_xong(d, a.co): continue
        tam = '%s.%d.dang.exr' % (d, os.getpid()); open(tam, 'wb').close(); t = time.time(); c = canh.dung_tuyen_tinh(e, l, f, tam, a.cat)
        canh.ghi_webp(canh.ma_hoa(c, a.phoi), d, a.q); os.replace(tam, d.rsplit('.', 1)[0] + '.exr') if a.exr else os.remove(tam)
        print('%s %s %.0fs  tb %.3f  p95 %.3f' % (ten, c.shape[1::-1], time.time() - t, c.mean(), np.percentile(c, 95)), flush=True)
