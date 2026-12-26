# -*- coding: utf-8 -*-
"""Dựng hình bằng Cycles ra EXR nhiều lớp: mỗi nhóm đèn một lớp, kèm albedo, pháp tuyến, độ sâu. Khử hạt và ghép hai lớp ở ghep.py.
  python dung.py --ra /tmp/exr --bo d --so 0 5 7 --co 1600 1000 --mau 40
  python dung.py --ra /tmp/thu --mat .2 -.3 1.2 --nhin .2 .7 1 --fov 40 --ten thu --co 640 400 --mau 24
Biến môi trường TEX trỏ tới thư mục ảnh do hinh_ve.py sinh ra."""
import sys, os, math, time, argparse, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector


def cai_dat(w, h, mau, nguong=.02, luong=0, it=16, hat=3):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = mau
    c.use_adaptive_sampling = True
    c.adaptive_threshold = nguong
    c.adaptive_min_samples = min(it, mau)
    c.use_denoising = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 8, 4, 3, 4, 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3.0
    c.sample_clamp_direct = 0
    c.blur_glossy = .8
    c.use_light_tree = True
    c.seed = hat
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.3
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_persistent_data = True
    r.film_transparent = False
    r.use_motion_blur = False
    r.use_compositing = r.use_sequencer = False
    if luong:
        r.threads_mode, r.threads = 'FIXED', luong
    sc.view_settings.view_transform = 'Raw'
    s = r.image_settings
    s.file_format = 'OPEN_EXR_MULTILAYER'
    s.color_mode, s.color_depth, s.exr_codec = 'RGBA', '16', 'ZIP'
    vl = sc.view_layers[0]
    vl.cycles.denoising_store_passes = True
    vl.use_pass_z = True


def may(eye, look, fovx):
    sc = bpy.context.scene
    ob = sc.camera
    if ob is None:
        ob = bpy.data.objects.new('may', bpy.data.cameras.new('may'))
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
    ob.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    return ob


def dung(dich, eye, look, fovx, cat=None):
    """Ghi EXR dưới tên tạm rồi mới đổi tên."""
    sc = bpy.context.scene
    may(eye, look, fovx)
    r = sc.render
    r.use_border = r.use_crop_to_border = cat is not None
    if cat:                                        # x0 y0 x1 y1 từ góc trên trái
        r.border_min_x, r.border_max_x, r.border_max_y, r.border_min_y = cat[0], cat[2], 1 - cat[1], 1 - cat[3]
    t = time.time()
    p = f'{dich}.{os.getpid()}.dang.exr'
    r.filepath = p
    bpy.ops.render.render(write_still=True)
    os.replace(p, dich)
    print(f'{os.path.basename(dich)} {time.time() - t:.0f}s {os.path.getsize(dich) / 1e6:.0f}MB', flush=True)


def dang_lam(dich):
    """Tệp đã có, hoặc một tiến trình khác còn sống đang dựng nó."""
    if os.path.exists(dich):
        return True
    for p in glob.glob(glob.escape(dich) + '.*.dang.exr') + glob.glob(glob.escape(dich) + '.*.giu'):
        try:
            os.kill(int(p.split('.')[-3] if p.endswith('.exr') else p.split('.')[-2]), 0)
            return True
        except (OSError, ValueError):
            pass
    return False


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--ra', required=True)
    a.add_argument('--bo', nargs='*', default=[])
    a.add_argument('--so', type=int, nargs='*')
    a.add_argument('--co', type=int, nargs=2, default=(1600, 1000))
    a.add_argument('--mau', type=int, default=40)
    a.add_argument('--nguong', type=float, default=.02)
    a.add_argument('--luong', type=int, default=0)
    a.add_argument('--cat', type=float, nargs=4)
    a.add_argument('--mat', type=float, nargs='*')
    a.add_argument('--nhin', type=float, nargs='*')
    a.add_argument('--fov', type=float, default=62)
    a.add_argument('--ten', nargs='*', default=['thu'])
    a.add_argument('--giu', action='store_true', help='bỏ qua hình đã có')
    a = a.parse_args()
    import canh, duong_may as DM
    t = time.time()
    canh.dung_canh()
    cai_dat(*a.co, a.mau, a.nguong, a.luong)
    print(f'cảnh {time.time() - t:.0f}s', flush=True)
    os.makedirs(a.ra, exist_ok=True)
    viec = []
    for bo in a.bo:
        for i in (a.so if a.so else range(DM.so_goc(bo))):
            viec.append((f'{bo}-{i:02d}', *DM.goc_may(bo, i)))
    if a.mat:
        for k in range(len(a.mat) // 3):
            viec.append((a.ten[k], tuple(a.mat[3 * k:3 * k + 3]), tuple(a.nhin[3 * k:3 * k + 3]), a.fov))
    for ten, eye, look, fov in viec:
        dich = f'{a.ra}/{ten}.exr'
        if a.giu:
            if dang_lam(dich):
                continue
            open(f'{dich}.{os.getpid()}.giu', 'w').close()
        dung(dich, eye, look, fov, a.cat)
        if a.giu:
            os.remove(f'{dich}.{os.getpid()}.giu')
