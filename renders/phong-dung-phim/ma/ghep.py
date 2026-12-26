# -*- coding: utf-8 -*-
"""EXR nhiều lớp -> khử hạt (OIDN, có albedo và pháp tuyến) -> lớp a (đèn phòng) và lớp b (màn hình phát trắng) -> WebP theo đường cong của trang.
  python ghep.py /tmp/exr/d-*.exr --ra ../out/views
  python ghep.py /tmp/thu/d-00.exr --ra /tmp/thu --xem .45        (ghép luôn a + .45 * b để xem)"""
import os, sys, argparse, glob
import numpy as np

# mức góp của từng nhóm đèn vào lớp a, chỉnh sau khi dựng không phải dựng lại
GOP = dict(ban=1.0, ke=1.0, ray=1.0, vuon=1.0, phu=1.0)
E_A, E_B = 2.0, 2.0          # mức phơi của hai lớp lúc ghi tệp (đặt 2 để chỗ tối đủ bậc xám); hình đúng ý là cong(a + phim * b), không nhân thêm


def _sang_man():
    import re
    return float(re.search(r'^SANG_MAN = ([\d.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vat_lieu.py'), encoding='utf8').read(), re.M).group(1))


SANG_MAN = _sang_man()


def cong(c):
    """Tuyến tính -> 0..1 (đường cong của trang)."""
    c = np.maximum(c, 0)
    return np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2)


def giai(y):
    """0..1 -> tuyến tính (nghịch đảo của cong)."""
    q = np.clip(y, 0, .9999) ** 2.2
    a, b, c = 2.51 - 2.43 * q, .03 - .59 * q, -.14 * q
    return (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a)


def doc_exr(p):
    import OpenEXR
    with OpenEXR.File(p, separate_channels=True) as f:
        k = f.parts[0].channels
        return {t: np.asarray(c.pixels, np.float32) for t, c in k.items()}


def lop(k, ten, duoi='RGB'):
    q = [t for t in k if t.endswith(f'.{ten}.{duoi[0]}')]
    if not q:
        raise KeyError(ten + ' không có trong ' + ', '.join(sorted(k)[:60]))
    g = q[0][:-1]
    return np.stack([k[g + d] for d in duoi], -1)


_oidn = None


def khu(mau, alb, nor, sach=True, hdr=True):
    """Khử hạt một lớp. alb, nor phải là bản đã lọc trước (sach=True)."""
    global _oidn
    import pyoidn
    if _oidn is None:
        _oidn = pyoidn.Device()
        _oidn.commit()
    h, w = mau.shape[:2]
    f = pyoidn.Filter(_oidn, 'RT')
    ra = np.zeros((h, w, 3), np.float32)
    giu = [np.ascontiguousarray(mau, np.float32)]
    f.set_image('color', giu[0], pyoidn.OIDN_FORMAT_FLOAT3, w, h)
    if alb is not None:
        giu += [np.ascontiguousarray(alb, np.float32), np.ascontiguousarray(nor, np.float32)]
        f.set_image('albedo', giu[1], pyoidn.OIDN_FORMAT_FLOAT3, w, h)
        f.set_image('normal', giu[2], pyoidn.OIDN_FORMAT_FLOAT3, w, h)
        f.set_bool('cleanAux', sach)
    f.set_image('output', ra, pyoidn.OIDN_FORMAT_FLOAT3, w, h)
    f.set_bool('hdr', hdr)
    f.commit()
    f.execute()
    return ra


def ghi(y, dich, q=89, hat=1):
    from PIL import Image
    rs = np.random.RandomState(hat)
    a = np.clip(y * 255 + rs.uniform(-.5, .5, y.shape[:2])[..., None], 0, 255).round().astype(np.uint8)
    t = dich + '.tam'
    im = Image.fromarray(a)
    if dich.endswith('.webp'):
        im.save(t, 'WEBP', quality=q, method=6)
    elif dich.endswith('.jpg'):
        im.save(t, 'JPEG', quality=q)
    else:
        im.save(t, 'PNG')
    os.replace(t, dich)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('tep', nargs='+')
    a.add_argument('--ra', required=True)
    a.add_argument('--xem', type=float)
    a.add_argument('--gop', nargs='*', default=[])
    a.add_argument('--ea', type=float, default=E_A)
    a.add_argument('--eb', type=float, default=E_B)
    a.add_argument('--duoi', default='webp')
    a.add_argument('--thu', action='store_true', help='chỉ in tên lớp')
    a = a.parse_args()
    g = dict(GOP, **{k: float(v) for k, v in (x.split('=') for x in a.gop)})
    os.makedirs(a.ra, exist_ok=True)
    for p in a.tep:
        k = doc_exr(p)
        if a.thu:
            print(sorted(k))
            continue
        ten = os.path.basename(p)[:-4]
        alb, nor = lop(k, 'Denoising Albedo'), lop(k, 'Denoising Normal', 'XYZ')
        alb = np.clip(alb, 0, 1)
        A = sum(lop(k, 'Combined_' + n) * v for n, v in g.items() if v)
        B = lop(k, 'Combined_man') / SANG_MAN
        A, B = khu(A, alb, nor, False), khu(B, alb, nor, False)
        if a.xem is not None:
            ghi(cong(A + B * a.xem), f'{a.ra}/{ten}.{a.duoi}')
        else:
            ghi(cong(A * a.ea), f'{a.ra}/{ten}-a.{a.duoi}', hat=1)
            ghi(cong(B * a.eb), f'{a.ra}/{ten}-b.{a.duoi}', hat=2)
        print(ten, 'a: tb %.4f max %.2f  b: tb %.4f max %.2f' % (A.mean(), A.max(), B.mean(), B.max()), flush=True)
