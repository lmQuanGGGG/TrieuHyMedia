# -*- coding: utf-8 -*-
"""EXR nhiều lớp -> khử hạt (OIDN, có albedo và pháp tuyến) -> lớp a (đèn phòng) và lớp b (màn hình phát trắng) -> WebP theo đường cong của trang.
  python ghep.py /tmp/exr/d-*.exr --ra ../out/views
  python ghep.py /tmp/thu/d-00.exr --ra /tmp/thu --xem .45        (ghép luôn a + .45 * b để xem)"""
import os, sys, argparse, glob
import numpy as np

# mức góp của từng nhóm đèn vào lớp a, chỉnh sau khi dựng không phải dựng lại
PHONG = 4 / 3                # cả phòng sáng thêm so với đèn đặt trong cảnh
GOP = dict(ban=.88, ke=.80, ray=1.25, vuon=1.0, phu=1.0)
E_A, E_B = 1.5, 2.0          # mức phơi của hai lớp lúc ghi tệp (để chỗ tối đủ bậc xám); hình đúng ý là cong(a + phim * b), không nhân thêm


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


def may_khu():
    global _oidn
    import pyoidn
    if _oidn is None:
        _oidn = pyoidn.Device()
        _oidn.commit()
    return pyoidn, _oidn


def loc(anh, ten):
    """Lọc riêng lớp màu nền ('albedo') hoặc pháp tuyến ('normal') trước, để khử hạt giữ được vân dệt, thớ gỗ."""
    pyoidn, d = may_khu()
    h, w = anh.shape[:2]
    vao, ra = np.ascontiguousarray(anh, np.float32), np.zeros((h, w, 3), np.float32)
    f = pyoidn.Filter(d, 'RT')
    f.set_image(ten, vao, pyoidn.OIDN_FORMAT_FLOAT3, w, h)
    f.set_image('output', ra, pyoidn.OIDN_FORMAT_FLOAT3, w, h)
    f.commit()
    f.execute()
    return ra


def khu(mau, alb, nor, sach=True, hdr=True):
    """Khử hạt một lớp. alb, nor phải là bản đã lọc trước bằng loc() (sach=True)."""
    pyoidn, _ = may_khu()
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


MAN = np.array([(-.28, .72, 1.48125), (.72, .72, 1.48125), (.72, .72, .91875), (-.28, .72, .91875)])      # bốn góc màn hình, trùng 'corners' trong scene.json


def sau_mep(ten, w, h):
    """Tâm từng điểm ảnh nằm sâu bao nhiêu điểm ảnh bên trong mép màn hình (âm: ở ngoài). Tính thẳng từ bốn góc và máy của hình 'ten'."""
    import duong_may as DM
    bo, i = ten.rsplit('-', 1)
    eye, look, fov = DM.goc_may(bo, int(i))
    e = np.array(eye)
    f = np.array(look) - e
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    u, F = np.cross(r, f), w / 2 / np.tan(np.radians(fov) / 2)
    x, y = (np.arange(w) + .5 - w / 2) / F, -(np.arange(h)[:, None] + .5 - h / 2) / F
    ra = np.full((h, w), 1e9)
    for k in range(4):
        n = np.cross(MAN[k] - e, MAN[(k + 1) % 4] - e)
        n *= np.sign(n @ (MAN.mean(0) - e))
        ra = np.minimum(ra, (n @ f + x * (n @ r) + y * (n @ u)) * F / np.hypot(n @ r, n @ u))
    return np.where((f[1] + x * r[1] + y * u[1]) * (MAN[0, 1] - e[1]) > 0, ra, -1e9)


def mep_man(B, ten, day=2):
    """Lớp b: mặt màn hình trắng đúng 1,0. Hạ dải hẹp quanh mép (2 điểm ảnh mỗi bên) về mức của khung đen, để lúc trang chiếu hình
    lên khối, khung không ăn lẹm màu trắng của màn hình thành một viền sáng. Trang tự vẽ phim lên nút tv nên không mất gì.
    Mép khung lấy từ bốn góc màn hình nên thẳng tuyệt đối; mép vật đứng trước màn hình (tai nghe, lá) lấy từ hình."""
    from scipy import ndimage as nd
    sd = sau_mep(ten, *B.shape[1::-1])
    trang = (B.mean(2) > .5) & (sd > 0)
    if trang.sum() < 50:
        return B
    che = nd.binary_dilation((sd > 1) & ~trang, iterations=day + 1)
    s = np.clip((sd - day) / 1.5, 0, 1)
    s = s * s * (3 - 2 * s) * (1 - nd.gaussian_filter(che.astype(np.float32), .7))          # 1: giữ trắng, 0: hạ về mức khung
    s[che] = 0
    thap = np.minimum(B, nd.minimum_filter(np.where((s > .01)[..., None], 9., B), size=(2 * day + 5, 2 * day + 5, 1), mode='nearest'))
    vung = ((sd > -day - .5) & (sd < 4) & nd.binary_dilation(trang, iterations=day + 3)) | (nd.binary_dilation(trang, iterations=day) & (sd >= 4))
    return np.where(vung[..., None], thap + (B - thap) * s[..., None], B).astype(np.float32)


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
        alb, nor = loc(np.clip(alb, 0, 1), 'albedo'), loc(nor, 'normal')
        A = sum(lop(k, 'Combined_' + n) * (v * PHONG) for n, v in g.items() if v)
        B = lop(k, 'Combined_man') / SANG_MAN
        A, B = khu(A, alb, nor), khu(B, alb, nor)
        if a.xem is None:
            B = mep_man(B, ten)
        if a.xem is not None:
            ghi(cong(A + B * a.xem), f'{a.ra}/{ten}.{a.duoi}')
        else:
            ghi(cong(A * a.ea), f'{a.ra}/{ten}-a.{a.duoi}', hat=1)
            ghi(cong(B * a.eb), f'{a.ra}/{ten}-b.{a.duoi}', hat=2)
        print(ten, 'a: tb %.4f max %.2f  b: tb %.4f max %.2f' % (A.mean(), A.max(), B.mean(), B.max()), flush=True)
