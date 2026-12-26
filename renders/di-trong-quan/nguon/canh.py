# -*- coding: utf-8 -*-
"""Lõi cảnh: gom món (khối + ma trận), dựng vào Blender, đèn, máy quay, dựng hình ra ảnh tuyến tính rồi mã hoá màu chung.
Một món = một lưới dùng cho một hay nhiều bản. ve: có trong hình; xuat: có trong khối giao."""
import bpy, os, sys, math, time, json
import numpy as np
from mathutils import Vector, Matrix
from luoi import *
import vat_lieu


def ra_phan(ds):
    """Phan / Mieng / danh sách lồng nhau -> danh sách Phan."""
    if isinstance(ds, Phan): return [ds]
    if isinstance(ds, Mieng):
        mv = np.array(ds.mv, object); tm = mv[ds.T[:, 0]] if len(ds.T) else np.array([]); L = []
        for m in dict.fromkeys(tm):
            T = ds.T[tm == m]; u, i = np.unique(T, return_inverse=True); L.append(Phan(ds.V[u], ds.N[u], ds.U[u], i.reshape(-1, 3), m, None, 'y'))
        return L
    r = []
    for d in ds: r += ra_phan(d)
    return r


def _noi(L):
    """Nối nhiều (V, T) thành một."""
    if not L: return None
    o = np.cumsum([0] + [len(v) for v, _ in L]); return np.concatenate([v for v, _ in L]), np.concatenate([np.asarray(t) + o[i] for i, (_, t) in enumerate(L)])


class Canh:
    """Mỗi món giữ hai bản: `phan` (mịn, để dựng hình) và `giu` + `giam` (để xuất khối; `giam` còn được giảm lưới trong xuat.py)."""
    def __init__(s): s.mon = []; s.den = []
    def them(s, ten, ds, khoi='dinh', loai='thuong', roi='', ch='A', khongbong=False, ve=True, xuat=True, M=None, **k):
        L = ra_phan(ds); P = gop(L); giu = [(p.V, p.T) if isinstance(p.nhe, str) else p.nhe for p in L if p.nhe is not None and len(p.T)]; giam = [(p.V, p.T) for p in L if p.nhe is None and len(p.T)]
        if P: s.mon.append(dict(ten=ten, phan=P, loai=loai, ve=ve, xuat=xuat, M=M if M is not None else [np.eye(4)], khongbong=khongbong, them=k, giu=_noi(giu), giam=_noi(giam)))
    def ban(s, ten, ds, Ms, **k):
        """Nhiều bản dùng chung một lưới. Ms: ma trận 4x4 hoặc (x, y, z, góc)."""
        s.them(ten, ds, M=[np.asarray(m, float) if np.ndim(m) == 2 else dat(*m) for m in Ms], **k)
    def nhom(s, ten, *den): s.den += [dict(d, nhom=ten) for d in den]

    # -------------------------------------------------- dựng vào Blender
    def lap(s, chi_xuat=False):
        bpy.ops.wm.read_factory_settings(use_empty=True); vat_lieu.quen(); sc = bpy.context.scene; s.ob = []; dem = {}
        for m in s.mon:
            if not (m['ve'] or chi_xuat): continue
            dem[m['ten']] = dem.get(m['ten'], -1) + 1; ten = m['ten'] + ('' if not dem[m['ten']] else '.%d' % dem[m['ten']]); me = s._luoi(ten, m['phan'], m['them'].get('sac'))
            for i, M in enumerate(m['M']):
                o = bpy.data.objects.new(ten if len(m['M']) == 1 else '%s-%02d' % (ten, i), me); o.matrix_world = Matrix(M.tolist()); sc.collection.objects.link(o); o['loai'] = m['loai']; o['xuat'] = m['xuat']; o['ve'] = m['ve']; s.ob.append(o); o.hide_render = not m['ve']
                if m['khongbong']: o.visible_shadow = False
                if m['loai'] == 'troi': o.visible_diffuse = o.visible_shadow = o.visible_volume_scatter = False
        # kính không soi chấm đèn: chấm sáng nằm trong hình sẽ dính lên trần, tường phía sau khi trang chiếu hình lên khối
        kg = bpy.data.collections.new('khong-soi-den')
        for o in s.ob:
            if o['loai'] in ('kinh', 'tv'): kg.objects.link(o)
        for x in kg.collection_objects: x.light_linking.link_state = 'EXCLUDE'
        for i, d in enumerate(s.den):
            o = s._den(i, d)
            if d.get('bong') and len(kg.objects): o.light_linking.receiver_collection = kg
            if d.get('khong'):      # đèn này không rọi vào các món kể tên
                kr = bpy.data.collections.new('khong-roi-%d' % i)
                for x in s.ob:
                    if x['loai'] in ('kinh', 'tv') or x.name.split('.')[0] in d['khong']: kr.objects.link(x)
                for x in kr.collection_objects: x.light_linking.link_state = 'EXCLUDE'
                o.light_linking.receiver_collection = kr
        bpy.context.view_layer.update(); return s
    def _luoi(s, ten, P, sac=None):
        me = bpy.data.meshes.new(ten); o = np.cumsum([0] + [len(p.V) for p in P]); V = np.concatenate([p.V for p in P]); N_ = np.concatenate([p.N for p in P]); U = np.concatenate([p.U for p in P]); T = np.concatenate([p.T + o[i] for i, p in enumerate(P)]); mi = np.concatenate([np.full(len(p.T), i) for i, p in enumerate(P)]); nt = len(T)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(nt * 3); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel()); me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(nt, dtype=np.int32) * 3); me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(nt, bool))
        for p in P: me.materials.append(vat_lieu.lay(p.m))
        me.uv_layers.new(name='uv').data.foreach_set('uv', U.astype(np.float32)[T.ravel()].ravel()); me.normals_split_custom_set_from_vertices(N_.astype(np.float32))
        if any(getattr(p, 'sac', None) is not None for p in P):
            a = me.attributes.new('sac', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.concatenate([np.asarray(p.sac, np.float32) if getattr(p, 'sac', None) is not None else np.zeros(len(p.V), np.float32) for p in P]))
        return me
    def _den(s, i, d):
        l = bpy.data.lights.new('den-%s-%d' % (d['nhom'], i), d['kieu']); l.color = d.get('mau', (1, 1, 1)); l.energy = d['w']; o = bpy.data.objects.new(l.name, l); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = d.get('bong', False)
        if d['kieu'] == 'SUN': l.angle = math.radians(d.get('goc', 1.2))
        elif d['kieu'] == 'POINT': l.shadow_soft_size = d.get('r', .03)
        elif d['kieu'] == 'SPOT': l.shadow_soft_size = d.get('r', .03); l.spot_size = math.radians(d.get('mo', 70)); l.spot_blend = d.get('nhoe', .5)
        elif d['kieu'] == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = d['co']; l.spread = math.radians(d.get('xoe', 180))
        if 'vt' in d: o.location = d['vt']
        if 'huong' in d:
            h = Vector(d['huong'])
            if 'ngang' in d: z = -h.normalized(); x = Vector(d['ngang']); x = (x - z * x.dot(z)).normalized(); o.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler()
            else: o.rotation_euler = h.to_track_quat('-Z', 'Y').to_euler()
        return o

    def chi_chenh(s):
        """Tắt mọi nguồn sáng, chỉ để đèn đã chỉnh sắc toả đúng phần chênh (mới trừ cũ). Ánh sáng cộng được, nên hình cũ cộng hình này là hình dưới đèn mới."""
        for i, d in enumerate(s.den):
            o = bpy.data.objects['den-%s-%d' % (d['nhom'], i)]
            if 'cu' in d: o.data.color = [max(0., a - b) for a, b in zip(d['mau'], d['cu'])]
            else: o.hide_render = True
        for t in [m.node_tree for m in bpy.data.materials if m.node_tree] + [bpy.context.scene.world.node_tree]:
            for n in t.nodes:
                if n.type in ('EMISSION', 'BACKGROUND'):
                    for l in list(n.inputs['Strength'].links): t.links.remove(l)
                    n.inputs['Strength'].default_value = 0.

    # -------------------------------------------------- trời: ánh sáng chung; vòm trời nhìn thấy là khối riêng (nha_ngoai.py)
    def troi(s, tren=(.050, .085, .165), chan=(.12, .14, .19), k=1.):
        w = bpy.data.worlds.new('troi'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = t.nodes.new; o = n('ShaderNodeOutputWorld'); b = n('ShaderNodeBackground'); g = n('ShaderNodeTexCoord'); x = n('ShaderNodeSeparateXYZ'); m = n('ShaderNodeMapRange'); q = n('ShaderNodeMix'); q.data_type = 'RGBA'
        t.links.new(g.outputs['Generated'], x.inputs[0]); t.links.new(x.outputs[2], m.inputs[0]); m.inputs[1].default_value = 0; m.inputs[2].default_value = .6; t.links.new(m.outputs[0], q.inputs[0]); q.inputs[6].default_value = (*chan, 1); q.inputs[7].default_value = (*tren, 1); t.links.new(q.outputs[2], b.inputs[0]); b.inputs[1].default_value = k; t.links.new(b.outputs[0], o.inputs[0])


# ------------------------------------------------------------------ dựng hình
def cai_dat(w, h, mau, nguong=.02, luong=0, it=16, khu=True):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = mau; c.use_adaptive_sampling = True; c.adaptive_threshold = nguong; c.adaptive_min_samples = min(it, mau); c.use_denoising = khu
    if khu: c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = [int(x) for x in os.environ.get('DOI', '10,4,3,8,24').split(',')]; c.light_sampling_threshold = float(os.environ.get('NGD', '.01')); c.use_auto_tile = False; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3.; c.sample_clamp_direct = 0; c.blur_glossy = .5; c.use_light_tree = True; c.seed = 3; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.35
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = True; r.use_motion_blur = False; r.film_transparent = False; r.dither_intensity = 0
    if luong: r.threads_mode, r.threads = 'FIXED', luong
    sc.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
def may(eye, look, fovx):
    """Máy lỗ kim."""
    sc = bpy.context.scene; o = sc.camera
    if o is None: o = bpy.data.objects.new('may', bpy.data.cameras.new('may')); sc.collection.objects.link(o); sc.camera = o
    c = o.data; c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(fovx); c.clip_start, c.clip_end = .01, 400; c.dof.use_dof = False; d = Vector(look) - Vector(eye); o.location = eye; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y'); return o
def dung_tuyen_tinh(eye, look, fovx, tam, cat=None):
    """Dựng, trả ảnh tuyến tính float32 (H, W, 3)."""
    may(eye, look, fovx); r = bpy.context.scene.render; r.use_border = r.use_crop_to_border = cat is not None
    if cat: r.border_min_x, r.border_max_x, r.border_max_y, r.border_min_y = cat[0], cat[2], 1 - cat[1], 1 - cat[3]
    r.filepath = tam; bpy.ops.render.render(write_still=True); return doc_exr(tam)
def doc_exr(tep):
    im = bpy.data.images.load(tep); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); return a
def ma_hoa(c, E):
    """Mã hoá màu chung cho mọi hình (trang giải ngược được)."""
    c = np.maximum(c, 0) * E; return np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2)
def ghi_webp(y, dich, q=89, hat=1):
    from PIL import Image
    a = y * 255 + np.random.RandomState(hat).uniform(-.5, .5, y.shape); im = Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)); t = dich + '.tam'; im.save(t, 'WEBP', quality=q, method=6) if dich.endswith('.webp') else im.save(t, 'PNG' if dich.endswith('.png') else 'JPEG'); os.replace(t, dich)
