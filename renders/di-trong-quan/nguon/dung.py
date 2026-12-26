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
if __name__ == '__main__':
    A = argparse.ArgumentParser(); a = A.add_argument
    a('--ra', default='.'); a('--bo', default='d'); a('--so', type=int, nargs='*'); a('--may', type=float, nargs='*', help='mắt(3) điểm nhìn(3) góc, lặp lại'); a('--ten', nargs='*'); a('--co', type=int, nargs=2, default=(640, 400)); a('--mau', type=int, default=24); a('--nguong', type=float, default=.03); a('--it', type=int, default=12); a('--luong', type=int, default=0); a('--cat', type=float, nargs=4); a('--duoi', default='webp'); a('--exr', action='store_true'); a('--bo-qua', action='store_true'); a('--phoi', type=float, default=E0); a('--q', type=int, default=89); a('--khong-khu', action='store_true')
    a = A.parse_args(); t = time.time(); C = nha.dung_canh(); C.lap(); C.troi(); canh.cai_dat(*a.co, a.mau, a.nguong, a.luong, a.it, not a.khong_khu); print('dựng khối %.1fs, %d vật' % (time.time() - t, len(C.ob)), flush=True); os.makedirs(a.ra, exist_ok=True)
    V = [('%s-%02d' % (a.bo, i), *duong.hinh(a.bo, i)) for i in a.so or []] + [((a.ten or [])[k] if a.ten and k < len(a.ten) else 'x%d' % k, a.may[7 * k:7 * k + 3], a.may[7 * k + 3:7 * k + 6], a.may[7 * k + 6]) for k in range(len(a.may or []) // 7)]
    for ten, e, l, f in V:
        d = os.path.join(a.ra, ten + '.' + a.duoi)
        if a.bo_qua and da_xong(d, a.co): continue
        tam = '%s.%d.dang.exr' % (d, os.getpid()); open(tam, 'wb').close(); t = time.time(); c = canh.dung_tuyen_tinh(e, l, f, tam, a.cat)
        canh.ghi_webp(canh.ma_hoa(c, a.phoi), d, a.q); os.replace(tam, d.rsplit('.', 1)[0] + '.exr') if a.exr else os.remove(tam)
        print('%s %s %.0fs  tb %.3f  p95 %.3f' % (ten, c.shape[1::-1], time.time() - t, c.mean(), np.percentile(c, 95)), flush=True)
