# -*- coding: utf-8 -*-
"""Dựng hình bằng Cycles.  Ví dụ:
  python dung.py --ra out/views --bo d --so 0 5 9 --co 1024 1152 --mau 96
  python dung.py --ra /tmp/thu --mat 2.0 --tram 1 --co 512 576 --mau 32 --cat .45 .3 1 .8
Biến môi trường TEX trỏ tới thư mục ảnh do hinh_ve.py sinh ra."""
import sys, os, math, time, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector

MOC = [-1.6, -0.7] + [float(i) for i in range(0, 16)] + [15.8]     # 19 mốc
NHIN, LOOK, PHOI = 'Khronos PBR Neutral', 'None', -0.42


def mat_may(i):
    return (MOC[i], -2.3, 1.45), (MOC[i], 0.0, 1.45)


def dat_mau(sc):
    sc.display_settings.display_device = 'sRGB'
    sc.view_settings.view_transform = NHIN
    try:
        sc.view_settings.look = LOOK
    except TypeError:
        sc.view_settings.look = 'None'
    sc.view_settings.exposure = PHOI
    sc.view_settings.gamma = 1.0


def doc16(tep):
    """Đọc PNG 16 bit đủ 16 bit (Pillow chỉ trả 8 bit). Trả uint16 RGB."""
    import cv2
    a = cv2.imread(tep, cv2.IMREAD_UNCHANGED)
    return (a if a.dtype == np.uint16 else a.astype(np.uint16) * 257)[..., 2::-1]


def nguoc_mau(tep_vao, tep_ra, rong, cao=None, den=.035, trang=.90):
    """Đổi ảnh màn hình sang ánh sáng cảnh sao cho sau đường cong màu nhìn thấy đúng ảnh gốc."""
    from PIL import Image
    sc = bpy.context.scene
    dat_mau(sc)
    im = Image.open(tep_vao).convert('RGB')
    im = im.resize((rong, cao or round(im.height * rong / im.width)), Image.LANCZOS)
    dich = np.asarray(im).astype(np.float64) / 255
    dich = den + (trang - den) * dich
    # bảng tra xuôi 40^3 trên trục log
    n = 40
    tr = np.concatenate([[0], np.geomspace(.0006, 24, n - 1)])
    g = np.stack(np.meshgrid(tr, tr, tr, indexing='ij'), -1).reshape(-1, 3)
    W = 320
    H = math.ceil(len(g) / W)
    px = np.zeros((H * W, 4), np.float32)
    px[:, 3] = 1
    px[:len(g), :3] = g
    b = bpy.data.images.new('bang', W, H, float_buffer=True)
    b.colorspace_settings.name = 'Linear Rec.709'
    b.pixels.foreach_set(px.ravel())
    s = sc.render.image_settings
    cu = (s.file_format, s.color_depth, s.color_mode)
    s.file_format, s.color_mode, s.color_depth = 'PNG', 'RGB', '16'
    t = tep_ra + '.bang.png'
    b.save_render(t, scene=sc)
    q = doc16(t)                                     # đọc thẳng tệp, tránh Blender tự đổi không gian màu lần nữa
    a = np.ones((H * W, 4))
    a[:, :3] = (q[::-1].astype(np.float64) / 65535).reshape(-1, 3)
    os.remove(t)
    s.file_format, s.color_depth, s.color_mode = cu
    F = a.reshape(-1, 4)[:len(g), :3].reshape(n, n, n, 3).astype(np.float64)
    from scipy.interpolate import RegularGridInterpolator
    I = RegularGridInterpolator((np.arange(n),) * 3, F, bounds_error=False, fill_value=None)
    lt = np.log(tr[1:])
    def chi(x):
        return np.where(x < tr[1], x / tr[1], 1 + (np.log(np.maximum(x, 1e-9)) - lt[0]) / (lt[-1] - lt[0]) * (n - 2))
    lin = lambda v: np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4)
    T = lin(dich).reshape(-1, 3)
    x = np.maximum(T * .9, 1e-4)
    for i in range(26):
        y = lin(I(np.clip(chi(x), 0, n - 1)))
        x = np.clip(x * np.clip((T + 2e-4) / (y + 2e-4), .4, 2.5) ** .8, 1e-6, 23)
    sai = np.abs(I(np.clip(chi(x), 0, n - 1)) - dich.reshape(-1, 3))
    h, w = dich.shape[:2]
    o = np.ones((h, w, 4), np.float32)
    o[..., :3] = x.reshape(h, w, 3)
    r = bpy.data.images.new('ra', w, h, float_buffer=True)
    r.colorspace_settings.name = 'Non-Color'             # để Blender ghi nguyên giá trị, không mã hoá sRGB
    r.pixels.foreach_set(o[::-1].ravel())
    r.filepath_raw = tep_ra
    r.file_format = 'OPEN_EXR'
    r.save()
    print('bù màu', os.path.basename(tep_ra), (w, h), 'lệch tb %.4f' % sai.mean(), flush=True)


def man_hinh_san():
    import hinh_ve
    T = os.environ['TEX']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nguoc_mau(hinh_ve.tim('public/home/careers-shoot.webp'), T + '/man-kiem.exr', 1024, None, .010, .90)
    nguoc_mau(hinh_ve.tim('public/cocodrama/app-player-vi.webp'), T + '/dt.exr', 460, None, .012, .92)


def cai_dat(w, h, mau, nguong=.02, luong=0, khu=True, it=16):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = mau
    c.use_adaptive_sampling = True
    c.adaptive_threshold = nguong
    c.adaptive_min_samples = min(it, mau)
    c.use_denoising = khu
    if khu:
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        c.denoising_prefilter = 'ACCURATE'
        c.denoising_quality = 'HIGH'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 10, 4, 4, 8, 16
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    c.sample_clamp_direct = 0
    c.blur_glossy = .6
    c.use_light_tree = True
    c.sampling_pattern = 'TABULATED_SOBOL' if hasattr(c, 'sampling_pattern') else c.sampling_pattern
    c.seed = 3
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.3
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_persistent_data = True
    r.film_transparent = False
    r.use_motion_blur = False
    if luong:
        r.threads_mode, r.threads = 'FIXED', luong
    dat_mau(sc)
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '16'
    r.image_settings.compression = 20
    r.dither_intensity = 0


def may(eye, look, fovx):
    sc = bpy.context.scene
    ob = sc.camera
    if ob is None:
        cd = bpy.data.cameras.new('may')
        ob = bpy.data.objects.new('may', cd)
        sc.collection.objects.link(ob)
        sc.camera = ob
    cd = ob.data
    cd.sensor_fit = 'HORIZONTAL'
    cd.angle = math.radians(fovx)
    cd.clip_start, cd.clip_end = .01, 60
    cd.dof.use_dof = False
    d = Vector(look) - Vector(eye)
    ob.location = eye
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('-Z', 'Y') if abs(d.normalized().z) < .999 else Vector((0, 0, d.z)).to_track_quat('-Z', 'Y')
    return ob


def ghi_webp(png, dich, q=84, png_giu=None):
    from PIL import Image
    a = doc16(png)                                 # hạ 16 -> 8 bit có rải hạt để tường không vằn
    rs = np.random.RandomState(1)
    a = np.clip(a / 257. + rs.triangular(-.5, 0, .5, a.shape[:2])[..., None] * .8, 0, 255).round().astype(np.uint8)
    im = Image.fromarray(a)
    t = dich + '.tam'
    im.save(t, 'WEBP', quality=q, method=6) if dich.endswith('.webp') else im.save(t, 'PNG')
    os.replace(t, dich)
    return im.size


def dung(dich, eye, look, fovx, cat=None):
    sc = bpy.context.scene
    may(eye, look, fovx)
    r = sc.render
    r.use_border = cat is not None
    r.use_crop_to_border = cat is not None
    if cat:                                        # x0 y0 x1 y1 từ góc trên trái
        r.border_min_x, r.border_max_x, r.border_max_y, r.border_min_y = cat[0], cat[2], 1 - cat[1], 1 - cat[3]
    t = time.time()
    p = f'{dich}.{os.getpid()}.dang.png'
    r.filepath = p
    bpy.ops.render.render(write_still=True)
    s = ghi_webp(p, dich)
    os.remove(p)
    print(f'{os.path.basename(dich)} {s} {time.time() - t:.0f}s', flush=True)


def da_xong(dich, co):
    """Tệp đã có, đúng cỡ đang dựng; hoặc một tiến trình khác còn sống đang dựng nó."""
    from PIL import Image
    import glob
    for p in glob.glob(glob.escape(dich) + '.*.dang.png'):
        try:
            os.kill(int(p.split('.')[-3]), 0)
            return True
        except (OSError, ValueError):
            pass
    try:
        return Image.open(dich).size == tuple(co)
    except OSError:
        return False


if __name__ == '__main__':
    A = argparse.ArgumentParser()
    A.add_argument('--ra', default='.')
    A.add_argument('--so', type=int, nargs='*')
    A.add_argument('--mat', type=float, nargs='*', help='các vị trí x của máy')
    A.add_argument('--tam', type=float, nargs=6, help='mắt và điểm nhìn tuỳ ý')
    A.add_argument('--bu', type=int, nargs='*', help='số thứ tự hình bù trong bu.json (góc ngang 60 độ)')
    A.add_argument('--dau', default='x', help='tiền tố tên tệp khi dùng --mat')
    A.add_argument('--fov', type=float, default=46)
    A.add_argument('--tram', type=int, nargs='*')
    A.add_argument('--co', type=int, nargs=2, default=(512, 576))
    A.add_argument('--mau', type=int, default=48)
    A.add_argument('--nguong', type=float, default=.02)
    A.add_argument('--it', type=int, default=16, help='số mẫu ít nhất trước khi xét dừng sớm')
    A.add_argument('--luong', type=int, default=0)
    A.add_argument('--cat', type=float, nargs=4)
    A.add_argument('--ten', default='')
    A.add_argument('--duoi', default='webp')
    A.add_argument('--bo-qua', action='store_true', help='bỏ qua tệp đã có đúng cỡ; hai tiến trình có thể nhận cùng danh sách, ngược chiều nhau')
    a = A.parse_args()
    T = os.environ['TEX']
    if not os.path.exists(T + '/man-kiem.exr') or not os.path.exists(T + '/dt.exr'):
        man_hinh_san()
    import canh
    t = time.time()
    canh.dung_canh(range(8) if a.tram is None else a.tram)
    cai_dat(a.co[0], a.co[1], a.mau, a.nguong, a.luong, it=a.it)
    print(f'dựng khối {time.time() - t:.1f}s', flush=True)
    os.makedirs(a.ra, exist_ok=True)
    viec = []
    for i in a.so or []:
        e, l = mat_may(i)
        viec.append((f'd-{i:02d}', e, l))
    for x in a.mat or []:
        viec.append((a.ten or f'{a.dau}{x:g}', (x, -2.3, 1.45), (x, 0, 1.45)))
    if a.bu is not None:
        L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')))
        a.fov = 60
        for i in a.bu:
            viec.append((f'fill-{i:02d}', L[i]['eye'], L[i]['look']))
    if a.tam:
        viec.append((a.ten or 'tuy-y', a.tam[:3], a.tam[3:]))
    for n, e, l in viec:
        d = os.path.join(a.ra, n + '.' + a.duoi)
        if a.bo_qua and da_xong(d, a.co):
            continue
        open(f'{d}.{os.getpid()}.dang.png', 'wb').close()          # giữ chỗ cho tiến trình kia biết
        dung(d, e, l, a.fov, a.cat)
