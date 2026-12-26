# -*- coding: utf-8 -*-
"""Dựng hình bằng Cycles: mỗi góc máy dựng MỘT lần, tách sáu nhóm đèn, khử hạt từng nhóm, cộng thành lớp a và b rồi mã hoá.
  TEX=... python dung.py --bo d --so 0 2 4 --co 1600 1000 --mau 40 --ra ../out/views
  TEX=... python dung.py --bo d --so 0 --co 960 600 --mau 24 --ra ../preview --tong        (cộng hai lớp thành một hình)
  TEX=... python dung.py --tam 3.3 -1.4 1.4 3.3 .2 .7 --fov 40 --ten xe --tong --ra /tmp     (góc tuỳ ý để soi)
EXR giữ lại (--giu THƯ_MỤC) để đổi mức phơi sáng mà không phải dựng lại."""
import sys, os, math, time, argparse, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import duong_may as DM

E = 1.7                                                              # mức phơi sáng chung, ghi vào views.json
KHUECH = {"nen": 2.7, "den1": 1.15, "den2": 1.0, "den3": .95, "den4": .85, "den5": 1.1}   # cường độ từng nhóm, cùng cho mọi hình


def ma_hoa(c, hat=1, nhieu=True):
    """Tuyến tính đã nhân E -> 8 bit theo công thức chung của trang."""
    c = np.maximum(c, 0)
    y = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2) * 255
    if nhieu:
        y = y + np.random.RandomState(hat).uniform(-.5, .5, y.shape)
    return np.clip(np.round(y), 0, 255).astype(np.uint8)


def giai_ma(y):
    """Ngược lại: 8 bit -> tuyến tính (đã nhân E)."""
    v = (np.asarray(y, np.float32) / 255) ** 2.2
    v = np.minimum(v, .9999)
    a, b, c = 2.51 - 2.43 * v, .03 - .59 * v, -.14 * v
    return (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a)


def cai_dat(w, h, mau, nguong=.02, luong=0, it=16):
    import bpy
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = mau, True, nguong, min(it, mau)
    c.use_denoising = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 9, 4, 4, 7, 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct, c.blur_glossy = 3.0, 0, .8
    c.use_light_tree = True
    c.seed = 3
    c.pixel_filter_type, c.filter_width = 'BLACKMAN_HARRIS', 1.35
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_persistent_data = True
    r.film_transparent = r.use_motion_blur = r.use_compositing = r.use_sequencer = False
    if luong:
        r.threads_mode, r.threads = 'FIXED', luong
    sc.view_settings.view_transform = 'Raw'
    vl = bpy.context.view_layer
    vl.cycles.denoising_store_passes = True
    s = r.image_settings
    s.media_type = 'MULTI_LAYER_IMAGE'
    s.file_format = 'OPEN_EXR_MULTILAYER'
    s.color_depth = '32'
    s.exr_codec = 'ZIPS' if False else 'NONE'


def may(eye, look, fovx):
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene
    ob = sc.camera
    if ob is None:
        ob = bpy.data.objects.new('may', bpy.data.cameras.new('may'))
        sc.collection.objects.link(ob)
        sc.camera = ob
    cd = ob.data
    cd.sensor_fit, cd.angle = 'HORIZONTAL', math.radians(fovx)
    cd.clip_start, cd.clip_end = .01, 40
    cd.dof.use_dof = False
    d = Vector(look) - Vector(eye)
    ob.location = eye
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    return ob


def doc_exr(tep):
    import OpenEXR
    f = OpenEXR.File(tep)
    k = {}
    for p in f.parts:
        for ten, ch in p.channels.items():
            k[(p.name(), ten)] = ch.pixels
    def lay(n):
        a = [v for (pn, ten), v in k.items() if pn.endswith('.' + n) or pn == n]
        if len(a) == 1 and a[0].ndim == 3:
            return np.ascontiguousarray(a[0][..., :3].astype(np.float32))
        o = {ten.split('.')[-1]: v for (pn, ten), v in k.items() if pn.endswith('.' + n) or pn == n}
        for bo in ('RGB', 'XYZ'):
            if all(c in o for c in bo):
                return np.ascontiguousarray(np.stack([o[c] for c in bo], -1).astype(np.float32))
        raise KeyError(n, list(k))
    return {g: lay('Combined_' + g) for g in DM.DU} | {'albedo': lay('Denoising Albedo'), 'normal': lay('Denoising Normal')}


def khu_hat(R):
    import pyoidn
    a, n = R['albedo'], R['normal']
    try:
        a2 = pyoidn.denoise(a, hdr=False, quality='high')
        n2 = pyoidn.denoise(n * .5 + .5, hdr=False, quality='high') * 2 - 1
    except Exception as e:
        print('khử hạt phụ lỗi', e)
        a2, n2 = a, n
    a2, n2 = np.ascontiguousarray(a2, np.float32), np.ascontiguousarray(n2, np.float32)
    return {g: np.maximum(np.asarray(pyoidn.denoise(R[g], a2, n2, hdr=True, clean_aux=True, quality='high')), 0) for g in DM.DU}


def cong(L, ten_nhom):
    r = None
    for g in ten_nhom:
        q = L[g] * (KHUECH[g] * E)
        r = q if r is None else r + q
    return r


def luu(anh, dich, q=90):
    from PIL import Image
    t = f'{dich}.{os.getpid()}.tam'
    im = Image.fromarray(anh)
    im.save(t, 'PNG') if dich.endswith('.png') else im.save(t, 'WEBP', quality=q, method=6)
    os.replace(t, dich)


def giao(L, lop, goc_ten, q=90, hat=1, tong=False):
    a, b = lop
    if tong:
        luu(ma_hoa(cong(L, tuple(a) + tuple(b)), hat), goc_ten + ('' if goc_ten.endswith(('.png', '.webp')) else '.webp'), q)
        return
    luu(ma_hoa(cong(L, a), hat), goc_ten + '-a.webp', q)
    if b:
        luu(ma_hoa(cong(L, b), hat + 500), goc_ten + '-b.webp', q)


def ghi_nhom(L, tep):
    t = f'{tep}.{os.getpid()}.tam.npz'
    np.savez(t, **{g: L[g].astype(np.float16) for g in DM.DU})
    os.replace(t, tep)


def doc_nhom(tep):
    with np.load(tep) as z:
        return {g: z[g].astype(np.float32) for g in DM.DU}


def dang_lam(tep):
    for p in glob.glob(glob.escape(tep) + '.*.dang'):
        try:
            os.kill(int(p.split('.')[-2]), 0)
            return True
        except (OSError, ValueError):
            pass
    return False


if __name__ == '__main__':
    A = argparse.ArgumentParser()
    A.add_argument('--bo', default='d')
    A.add_argument('--so', type=int, nargs='*')
    A.add_argument('--tam', type=float, nargs=6)
    A.add_argument('--fov', type=float)
    A.add_argument('--ten', default='tuy-y')
    A.add_argument('--co', type=int, nargs=2, default=(960, 600))
    A.add_argument('--mau', type=int, default=32)
    A.add_argument('--nguong', type=float, default=.02)
    A.add_argument('--it', type=int, default=16)
    A.add_argument('--luong', type=int, default=0)
    A.add_argument('--ra', default='.')
    A.add_argument('--giu', default='', help='thư mục giữ sáu nhóm đèn đã khử hạt (npz)')
    A.add_argument('--tong', action='store_true')
    A.add_argument('--png', action='store_true')
    A.add_argument('--phan', nargs='*', help='chỉ dựng vài phần của cảnh')
    A.add_argument('--bo-qua', action='store_true')
    A.add_argument('--e', type=float)
    A.add_argument('--q', type=int, default=90)
    a = A.parse_args()
    if a.e:
        E = a.e
    import bpy, canh
    t = time.time()
    canh.dung_canh(a.phan)
    cai_dat(a.co[0], a.co[1], a.mau, a.nguong, a.luong, a.it)
    print(f'dựng khối {time.time() - t:.1f}s', flush=True)
    os.makedirs(a.ra, exist_ok=True)
    viec = []
    if a.tam:
        viec.append((a.ten, a.tam[:3], a.tam[3:], a.fov or 50., (DM.DU, ())))
    else:
        import json
        bang = {'d': DM.D, 'm': DM.M}.get(a.bo) or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')))
        for i in (a.so if a.so is not None else range(12)):
            e, l = (bang[i]['eye'], bang[i]['look']) if a.bo == 'fill' else bang[i]
            viec.append((f'{a.bo}-{i:02d}', e, l, a.fov or DM.FOV[a.bo], DM.LOP[i] if a.bo != 'fill' else (DM.DU, ())))
    for n, e, l, f, lop in viec:
        goc = os.path.join(a.ra, n)
        moc = goc + ('.png' if a.png else '.webp' if a.tong else '-a.webp')
        if a.bo_qua:
            from PIL import Image
            try:
                if Image.open(moc).size == tuple(a.co) or dang_lam(goc):
                    continue
            except OSError:
                if dang_lam(goc):
                    continue
        dg = f'{goc}.{os.getpid()}.dang'
        open(dg, 'wb').close()
        t = time.time()
        may(e, l, f)
        x = f'{os.environ.get("EXR", "/tmp")}/{n}.{os.getpid()}.exr'
        bpy.context.scene.render.filepath = x
        bpy.ops.render.render(write_still=True)
        t1 = time.time()
        L = khu_hat(doc_exr(x))
        os.remove(x)
        if a.giu:
            os.makedirs(a.giu, exist_ok=True)
            ghi_nhom(L, f'{a.giu}/{n}.npz')
        giao(L, lop, goc + ('.png' if a.png else ''), a.q, 1 + len(n) + int(''.join(c for c in n if c.isdigit()) or 0), a.tong)
        os.remove(dg)
        tb = {g: round(float(L[g].mean()), 4) for g in DM.DU}
        print(f'{n} dựng {t1 - t:.0f}s, khử hạt và lưu {time.time() - t1:.0f}s, trung bình {tb}', flush=True)
