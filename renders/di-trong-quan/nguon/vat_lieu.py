# -*- coding: utf-8 -*-
"""Vật liệu Cycles cho cảnh đi trong quán. Mỗi tên vật liệu trong mã dựng khối ứng với một dòng ở BANG.
Ảnh bề mặt lấy từ thư mục TEX (ve_be_mat.py, hinh_in.py). Tia dội khuếch tán dùng màu phẳng cho nhanh."""
import bpy, os, json, math
import numpy as np
TEX = os.environ.get('TEX', '/tmp/tex')
_kho, _tex = {}, {}


def tt(h, k=1.0):
    """#rrggbb -> tuyến tính RGBA, nhân k."""
    if not isinstance(h, str): return (*[c * k for c in h[:3]], 1)
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c], 1)
def so_tex(t):
    if t not in _tex: _tex[t] = json.load(open(os.path.join(TEX, t + '.json')))
    return _tex[t]


class N:
    """Viết nút cho gọn."""
    def __init__(s, ten):
        s.m = bpy.data.materials.new(ten); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s._uv = None
    def n(s, kieu, vao=None, **kw):
        x = s.t.nodes.new('ShaderNode' + kieu)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (vao or {}).items(): s.noi(v, x.inputs[k])
        return x
    def noi(s, v, i):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], i)
        else:
            if i.type == 'RGBA' and isinstance(v, str): v = tt(v)
            i.default_value = v
    def toan(s, op, a, b=None, c=None, kep=False):
        x = s.t.nodes.new('ShaderNodeMath'); x.operation = op; x.use_clamp = kep
        for i, v in enumerate((a, b, c)):
            if v is not None: s.noi(v, x.inputs[i])
        return x.outputs[0]
    def tron(s, f, a, b, kieu='MIX'):
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = kieu; x.clamp_factor = True; x.clamp_result = False
        s.noi(f, x.inputs[0]); s.noi(a, x.inputs[6]); s.noi(b, x.inputs[7]); return x.outputs[2]
    def doi(s, v, a, b, c=0.0, d=1.0, em=False):
        x = s.t.nodes.new('ShaderNodeMapRange'); x.clamp = True
        if em: x.interpolation_type = 'SMOOTHSTEP'
        for i, q in enumerate((v, a, b, c, d)): s.noi(q, x.inputs[i])
        return x.outputs[0]
    def toa(s, kieu='Object', sc=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
        c = s.t.nodes.new('ShaderNodeTexCoord'); m = s.t.nodes.new('ShaderNodeMapping'); s.t.links.new(c.outputs[kieu], m.inputs[0])
        m.inputs['Location'].default_value = loc; m.inputs['Rotation'].default_value = rot; m.inputs['Scale'].default_value = sc; return m.outputs[0]
    def vt(s): return s.n('NewGeometry').outputs['Position']
    def nhieu(s, vec, sc=5., ct=3., rg=.5, meo=0.):
        x = s.t.nodes.new('ShaderNodeTexNoise'); s.noi(vec, x.inputs['Vector']); x.inputs['Scale'].default_value = sc; x.inputs['Detail'].default_value = ct; x.inputs['Roughness'].default_value = rg; x.inputs['Distortion'].default_value = meo; return x.outputs[0]
    def uv(s, k=1.0, xoay=0):
        q = (k, xoay)
        u = s.n('UVMap', uv_map='uv').outputs[0]
        if k == 1.0 and not xoay: return u
        return s.n('Mapping', {'Vector': u, 'Scale': (k, k, 1), 'Rotation': (0, 0, math.radians(xoay))}).outputs[0]
    def anh(s, tep, vec, mau='sRGB', lap='REPEAT', loc='Linear'):
        x = s.t.nodes.new('ShaderNodeTexImage'); p = tep if os.path.isabs(tep) else os.path.join(TEX, tep); x.image = bpy.data.images.load(p, check_existing=True); x.image.colorspace_settings.name = mau; x.extension = lap; x.interpolation = loc; s.noi(vec, x.inputs[0]); return x
    def go(s, cao, manh=1., cach=.001, them=None):
        b = s.t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = manh; b.inputs['Distance'].default_value = cach; s.noi(cao, b.inputs['Height'])
        if them is not None: s.noi(them, b.inputs['Normal'])
        return b.outputs[0]
    def bs(s, mau, nham=.5, kim=0., phap=None, **kw):
        p = s.t.nodes.new('ShaderNodeBsdfPrincipled'); s.noi(mau, p.inputs['Base Color']); s.noi(nham, p.inputs['Roughness']); s.noi(kim, p.inputs['Metallic'])
        if phap is not None: s.noi(phap, p.inputs['Normal'])
        for k, v in kw.items(): s.noi(v, p.inputs[k.replace('_', ' ')])
        return p.outputs[0]
    def xong(s, sh, xa=None, phat=False):
        """xa: màu phẳng cho tia dội khuếch tán (không ai thấy vân ở đó)."""
        if xa is not None:
            d = s.n('BsdfDiffuse', {'Color': xa}).outputs[0]; sh = s.n('MixShader', {0: s.n('LightPath').outputs['Is Diffuse Ray'], 1: sh, 2: d}).outputs[0]
        s.t.links.new(sh, s.out.inputs[0])
        if not phat and hasattr(s.m, 'cycles') and hasattr(s.m.cycles, 'emission_sampling'): s.m.cycles.emission_sampling = 'NONE'
        return s.m


# ------------------------------------------------------------------ các họ vật liệu
def tex(ten, anh, mau=None, k=1., uv=1., cao=1., nham=(1., 0.), bong=.4, may=.07, may_s=.9, lop=0., lop_n=.2, sheen=0., kim=0., xoay=0, sac=0., tho=0.):
    """Bề mặt theo ảnh: màu nhuộm về `mau`, độ cao thật (mét), độ nhám = ảnh*a+b, loang mây lớn chống lặp."""
    s = N(ten); u = s.uv(uv, xoay); q = so_tex(anh)
    if mau is None: nh = (k, k, k, 1)
    else: m = tt(mau); nh = (*[min(3., m[i] / max(q['tb'][i], 1e-4)) * k for i in range(3)], 1)
    c = s.tron(1., s.anh(anh + '-mau.png', u).outputs[0], nh, 'MULTIPLY'); g = s.vt()
    n = s.nhieu(g, may_s, 3, .55)
    if may: c = s.tron(1., c, s.n('CombineColor', {0: s.doi(n, .25, .75, 1 - may, 1 + may), 1: s.doi(n, .25, .75, 1 - may, 1 + may), 2: s.doi(n, .25, .75, 1 - may, 1 + may)}).outputs[0], 'MULTIPLY')
    if sac: a = s.doi(s.n('Attribute', attribute_name='sac').outputs['Fac'], 0, 1, 1 - sac, 1 + sac); c = s.tron(1., c, s.n('CombineColor', {0: a, 1: a, 2: a}).outputs[0], 'MULTIPLY')
    if tho: t1 = s.nhieu(g, 46, 6, .72, .4); t2 = s.nhieu(g, 9, 4, .6); a = s.toan('MULTIPLY', s.doi(t1, .30, .70, 1 - tho, 1 + tho * .8), s.doi(t2, .32, .68, 1 - tho * .8, 1 + tho * .5)); c = s.tron(1., c, s.n('CombineColor', {0: a, 1: a, 2: a}).outputs[0], 'MULTIPLY')
    r = s.toan('MULTIPLY_ADD', s.anh(anh + '-nham.png', u, 'Non-Color').outputs[0], nham[0], nham[1])
    if may: r = s.toan('ADD', r, s.doi(n, .25, .75, -.05, .05), kep=True)
    ph = s.go(s.anh(anh + '-cao.png', u, 'Non-Color').outputs[0], min(1., cao), q['cao'] * max(1., cao), s.go(t1, .5, .0022) if tho else None) if cao else None
    kw = dict(Specular_IOR_Level=bong)
    if lop: kw.update(Coat_Weight=lop, Coat_Roughness=lop_n)
    if sheen: kw.update(Sheen_Weight=sheen, Sheen_Roughness=.45)
    xa = tuple(min(.95, q['tb'][i] * nh[i]) for i in range(3)) + (1,)
    return s.xong(s.bs(c, r, kim, ph, **kw), xa)
def son(ten, mau, nham=.45, kim=0., hat=.10, hat_s=420, lop=0., lem=.12, bong=.5, truc=None):
    """Sơn tĩnh điện, nhựa, men: lấm nhẹ, độ nhám loang, hạt li ti."""
    s = N(ten); o = s.toa(); k = s.nhieu(o, 13, 3, .6); c = s.tron(s.doi(k, .35, .75, 0, lem), mau, tt(mau, .55)); r = s.toan('ADD', nham, s.doi(k, .3, .75, -.05, .09), kep=True)
    ph = s.go(s.nhieu(o, hat_s, 2), hat, .0006) if hat else None
    kw = dict(Specular_IOR_Level=bong)
    if lop: kw.update(Coat_Weight=lop, Coat_Roughness=.08)
    return s.xong(s.bs(c, r, kim, ph, **kw), tt(mau, .95 if not kim else .6))
def kim_loai(ten, mau='#b9b9b6', nham=.22, xuoc=(14, 14, 700)):
    s = N(ten); o = s.toa(); k = s.nhieu(o, 22, 3, .6); v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': xuoc}).outputs[0], 1, 2, .55)
    return s.xong(s.bs(s.tron(s.doi(k, .45, .8, 0, .10), mau, tt(mau, .6)), s.toan('ADD', nham, s.toan('ADD', s.doi(k, .35, .75, -.02, .05), s.doi(v, .4, .7, 0, .06))), 1, s.go(v, .05, .0003)), tt(mau, .6))
def inox(ten, mau='#cbc9c4', nham=.31):
    """Inox mờ của tay nắm, chân đèn: thanh mảnh nên không vẽ vết xước (vẽ thì thành lốm đốm như vỏ cây)."""
    s = N(ten); return s.xong(s.bs(tt(mau), nham, 1), tt(mau, .6))
def nhom_min(ten, mau='#8b97a5', nham=.42, kim=.45):
    """Nhôm phun cát nhuộm xám của máy tính: mịn, không vết; pha chút khuếch tán để còn ra màu nhôm khi soi mặt bàn gỗ."""
    s = N(ten); k = s.nhieu(s.toa(), 9, 2, .5); return s.xong(s.bs(tt(mau), s.toan('ADD', nham, s.doi(k, .35, .7, -.02, .04)), kim), tt(mau, .7))
def kinh(ten, mau=(.955, .972, .962), nhan=1.6, ban=.012, tran=.34):
    """Kính tấm mỏng: xuyên thẳng, phản chiếu theo Fresnel của hai mặt, chút bụi tay."""
    s = N(ten); f = s.n('Fresnel', {'IOR': 1.5}).outputs[0]; f = s.toan('MINIMUM', s.toan('MULTIPLY', f, nhan), tran); lp = s.n('LightPath')      # như chụp qua kính lọc phân cực: phản chiếu xiên không quá `tran`
    t = s.n('BsdfTransparent', {'Color': (*mau, 1)}).outputs[0]; g = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': 0.}).outputs[0]
    if ban: b = s.doi(s.nhieu(s.vt(), 2.3, 5, .65), .52, .78, 0, ban); t = s.n('MixShader', {0: b, 1: t, 2: s.n('BsdfDiffuse', {'Color': (.7, .7, .7, 1)}).outputs[0]}).outputs[0]
    m = s.n('MixShader', {0: f, 1: t, 2: g}).outputs[0]; th = s.n('BsdfTransparent', {'Color': (*mau, 1)}).outputs[0]
    q = s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])
    return s.xong(s.n('MixShader', {0: q, 1: m, 2: th}).outputs[0])
def thuy_tinh(ten, mau=(.97, .98, .97), ior=1.46, nham=0.):
    """Thuỷ tinh đặc (ly, bình): khúc xạ thật, bóng đổ cho ánh sáng lọt qua."""
    s = N(ten); g = s.n('BsdfGlass', {'Color': (*mau, 1), 'Roughness': nham, 'IOR': ior}).outputs[0]; t = s.n('BsdfTransparent', {'Color': (*[c * .95 for c in mau], 1)}).outputs[0]; lp = s.n('LightPath')
    return s.xong(s.n('MixShader', {0: s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), 1: g, 2: t}).outputs[0])
def bong_thuy_tinh(ten, mau=(1., .96, .88)):
    """Vỏ bóng đèn: mỏng, chỉ phản chiếu ở rìa."""
    s = N(ten); f = s.toan('MULTIPLY', s.n('Fresnel', {'IOR': 1.45}).outputs[0], 1.4, kep=True); lp = s.n('LightPath'); t = s.n('BsdfTransparent', {'Color': (*mau, 1)}).outputs[0]; g = s.n('BsdfGlossy', {'Roughness': .02}).outputs[0]
    return s.xong(s.n('MixShader', {0: s.toan('MULTIPLY', f, s.toan('SUBTRACT', 1, s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']))), 1: t, 2: g}).outputs[0])
def phat(ten, mau, w, nen='#e8e0d0', anh=None, mat=None, nhom=1.):
    """Mặt phát sáng thấy được từ máy và trong phản chiếu; ánh sáng thật do đèn trong den.py lo nên tia khuếch tán bỏ qua."""
    s = N(ten); lp = s.n('LightPath'); c = (*mau, 1)
    if anh: c = s.tron(1., s.anh(anh, s.uv(), lap='EXTEND', loc='Cubic').outputs[0], (*mau, 1), 'MULTIPLY')
    e = s.n('Emission', {'Color': c, 'Strength': w}).outputs[0]; d = s.bs(nen, .4) if mat is None else s.bs(nen, mat, 0, None, Specular_IOR_Level=.3)
    v = s.n('AddShader', {0: e, 1: d}).outputs[0]; return s.xong(s.n('MixShader', {0: lp.outputs['Is Diffuse Ray'], 1: v, 2: s.n('BsdfDiffuse', {'Color': nen}).outputs[0]}).outputs[0])
def la(ten, mau, mau2, nham=.42, trong=.42, k=1., day=95, phu_=.35, song=.55, noi=.5):
    """Lá cây thật: hai mặt, xuyên sáng, gân giữa sáng hơn, mỗi lá một sắc (thuộc tính 'sac')."""
    s = N(ten); a = s.n('Attribute', attribute_name='sac').outputs['Fac']; o = s.vt(); n = s.nhieu(o, 38, 3, .6); u = s.n('SeparateXYZ', {'Vector': s.uv()})      # day: độ dày gân phụ; phu_, song: gân phụ và sống lá đậm tới đâu; noi: gân nổi
    gan = s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', u.outputs[0], .5)), .012, .045, 1, 0); phu = s.toan('SINE', s.toan('MULTIPLY', s.toan('SUBTRACT', u.outputs[1], s.toan('MULTIPLY', s.toan('ABSOLUTE', s.toan('SUBTRACT', u.outputs[0], .5)), .55)), day)); phu = s.doi(phu, .72, 1, 0, 1)
    c = s.tron(a, tt(mau, k), tt(mau2, k)); c = s.tron(s.doi(n, .3, .75, 0, .35), c, tt(mau, k * .6)); c = s.tron(s.toan('MULTIPLY', s.toan('MAXIMUM', gan, s.toan('MULTIPLY', phu, phu_)), song), c, tt('#a9b56c', k))
    b = s.go(s.toan('ADD', s.toan('MULTIPLY', gan, -.7), s.toan('ADD', s.toan('MULTIPLY', phu, -.5), s.toan('MULTIPLY', n, .5))), noi, .0012); p = s.bs(c, s.doi(n, .3, .7, nham - .06, nham + .10), 0, b, Specular_IOR_Level=.45)
    tl = s.n('BsdfTranslucent', {'Color': s.tron(1., c, (1.25, 1.35, .62, 1), 'MULTIPLY'), 'Normal': b}).outputs[0]; return s.xong(s.n('MixShader', {0: trong, 1: p, 2: tl}).outputs[0])
def la_the(ten, mau=(1, 1, 1)):
    """Thẻ lá có lỗ (chỉ dùng cho bản xem thử)."""
    s = N(ten); x = s.anh('la.webp', s.uv(), loc='Linear'); c = s.tron(1., x.outputs[0], (*mau, 1), 'MULTIPLY'); p = s.bs(c, .45, 0, None, Specular_IOR_Level=.35); tl = s.n('BsdfTranslucent', {'Color': c}).outputs[0]; m = s.n('MixShader', {0: .4, 1: p, 2: tl}).outputs[0]
    return s.xong(s.n('MixShader', {0: s.toan('GREATER_THAN', x.outputs[1], .5), 1: s.n('BsdfTransparent').outputs[0], 2: m}).outputs[0])
def in_(ten, tep, nham=.6, bong=.3, lop=0.):
    """Mặt có hình in, chữ, tranh theo UV 0..1."""
    s = N(ten); return s.xong(s.bs(s.anh(tep, s.uv(), lap='EXTEND', loc='Cubic').outputs[0], nham, 0, s.go(s.nhieu(s.toa(), 600, 2), .06, .0003), Specular_IOR_Level=bong, **(dict(Coat_Weight=lop, Coat_Roughness=.03) if lop else {})))
def lop_mo(ten):
    """Tấm lợp mờ ngoài hiên: mặt dưới bắt ánh vàng của bóng đèn, bụi và lá đọng thành mảng, vài chỗ trong hơn cho trời xanh lọt qua."""
    s = N(ten); g = s.vt(); u = s.n('Mapping', {'Vector': g, 'Scale': (.42, .42, .42)}).outputs[0]; k = s.nhieu(g, 1.1, 6, .66, .6); k2 = s.nhieu(g, 6.5, 4, .6); vet = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (3.2, .35, 1)}).outputs[0], 2.4, 5, .62)
    c = s.tron(s.doi(k, .30, .70), (.66, .47, .20, 1), (.30, .19, .070, 1)); c = s.tron(s.doi(k2, .52, .74, 0, .55), c, (.12, .078, .030, 1)); c = s.tron(s.doi(vet, .50, .70, 0, .45), c, (.50, .39, .20, 1)); c = s.tron(.35, c, s.anh('tam-mo-mau.png', u).outputs[0], 'MULTIPLY')
    b = s.go(s.toan('ADD', s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (1, .22, 1)}).outputs[0], 4.2, 3, .5), s.toan('MULTIPLY', k2, .15)), .6, .012); duc = s.doi(s.toan('ADD', s.toan('MULTIPLY', k, .7), s.toan('MULTIPLY', vet, .3)), .36, .60, .97, .58)
    t = s.n('BsdfRefraction', {'Color': (.70, .54, .26, 1), 'Roughness': .26, 'IOR': 1.02}).outputs[0]; d = s.n('MixShader', {0: .42, 1: s.n('BsdfDiffuse', {'Color': c, 'Normal': b}).outputs[0], 2: s.n('BsdfTranslucent', {'Color': c, 'Normal': b}).outputs[0]}).outputs[0]; m = s.n('MixShader', {0: duc, 1: t, 2: d}).outputs[0]
    f = s.toan('MULTIPLY', s.n('Fresnel', {'IOR': 1.52, 'Normal': b}).outputs[0], 1.5, kep=True); m = s.n('MixShader', {0: f, 1: m, 2: s.n('BsdfGlossy', {'Roughness': s.doi(k, .3, .7, .07, .26), 'Normal': b, 'Color': (.95, .93, .90, 1)}).outputs[0]}).outputs[0]; lp = s.n('LightPath')
    return s.xong(s.n('MixShader', {0: lp.outputs['Is Shadow Ray'], 1: m, 2: s.n('BsdfTransparent', {'Color': (.36, .30, .18, 1)}).outputs[0]}).outputs[0])
def long_chao(ten, mau=(1., .83, .62), giua=1.75, vanh=.62):
    """Lòng chao đèn tráng men: sáng nhất ở giữa, dịu dần ra vành. Chỉ máy và tia phản chiếu thấy; ánh sáng thật do đèn trong den.py."""
    s = N(ten); g = s.n('NewGeometry'); z = s.toan('POWER', s.toan('ABSOLUTE', s.n('SeparateXYZ', {'Vector': g.outputs['Normal']}).outputs[2]), 1.6); k = s.toan('ADD', vanh, s.toan('MULTIPLY', z, giua - vanh)); lp = s.n('LightPath')
    return s.xong(s.n('MixShader', {0: lp.outputs['Is Diffuse Ray'], 1: s.n('Emission', {'Color': (*mau, 1), 'Strength': k}).outputs[0], 2: s.n('BsdfDiffuse', {'Color': (.80, .77, .70, 1)}).outputs[0]}).outputs[0])
def vo_bong(ten, mau=(1., .47, .13), giua=1.5, ria=.45):
    """Vỏ bóng dây tóc: thuỷ tinh mỏng ngậm ánh sợi đốt."""
    s = N(ten); f = s.toan('MULTIPLY', s.n('Fresnel', {'IOR': 1.45}).outputs[0], 1.4, kep=True); lp = s.n('LightPath'); w = s.toan('POWER', s.toan('SUBTRACT', 1, s.n('LayerWeight', {'Blend': .5}).outputs[1]), 2.); k = s.toan('ADD', ria, s.toan('MULTIPLY', w, giua - ria))
    t = s.n('AddShader', {0: s.n('BsdfTransparent', {'Color': (1., .90, .74, 1)}).outputs[0], 1: s.n('Emission', {'Color': (*mau, 1), 'Strength': k}).outputs[0]}).outputs[0]; m = s.n('MixShader', {0: f, 1: t, 2: s.n('BsdfGlossy', {'Roughness': .02}).outputs[0]}).outputs[0]
    return s.xong(s.n('MixShader', {0: s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), 1: m, 2: s.n('BsdfTransparent', {'Color': (1., .92, .80, 1)}).outputs[0]}).outputs[0])
def tham_cu(ten, mau, toi=.62, sang=1.18):
    """Thảm dệt máy kiểu cũ: mảng hoa văn mòn, chỗ đậm chỗ nhạt, sợi lông ngắn."""
    s = N(ten); u = s.uv(); q = so_tex('tham'); m = tt(mau); g = s.vt(); k = s.nhieu(g, 3.2, 6, .70, 1.4); k2 = s.nhieu(g, 17, 4, .65, .8); k3 = s.nhieu(g, 1.1, 2, .5)
    nh = s.tron(s.doi(s.toan('ADD', s.toan('MULTIPLY', k, .62), s.toan('MULTIPLY', k2, .38)), .40, .60), tt(mau, toi), tt(mau, sang)); nh = s.tron(s.doi(k3, .3, .7, 0, .22), nh, tt(mau, .7)); c = s.tron(1., s.anh('tham-mau.png', u).outputs[0], nh, 'MULTIPLY'); c = s.tron(1., c, tuple(min(4., 1 / max(q['tb'][i], 1e-3)) for i in range(3)) + (1,), 'MULTIPLY')
    return s.xong(s.bs(c, .92, 0, s.go(s.anh('tham-cao.png', u, 'Non-Color').outputs[0], 1., q['cao']), Specular_IOR_Level=.1, Sheen_Weight=.12, Sheen_Roughness=.5), tt(mau, .95))


def go_tho(ten, mau='#8a6238', sac=.24, sam=.55):
    """Gỗ dầm ngoài trời: thớ xẻ thô, vệt nước chảy dọc thớ, đường nứt mảnh, chỗ xỉn chỗ còn màu gỗ."""
    s = N(ten); u = s.uv(); q = so_tex('go-teak'); m = tt(mau); g = s.vt(); K = lambda a, b, ct=5, meo=0.: s.nhieu(s.n('Mapping', {'Vector': u, 'Scale': (a, b, 1)}).outputs[0], 1., ct, .62, meo)
    c = s.anh('go-teak-mau.png', u).outputs[0]; nh = tuple(1 / max(q['tb'][i], 1e-3) for i in range(3)) + (1,); c = s.tron(1., c, nh, 'MULTIPLY'); c = s.n('Gamma', {'Color': c, 'Gamma': 2.1}).outputs[0]; c = s.tron(1., c, m, 'MULTIPLY')
    v1 = K(26, .9); v2 = K(70, 1.6, 4); v3 = K(9, .55, 4); lo = s.nhieu(g, 1.25, 4, .6); dam = s.toan('MULTIPLY', s.doi(v1, .46, .68), sam); c = s.tron(dam, c, tt(mau, .26)); c = s.tron(s.doi(v3, .50, .70, 0, .5), c, (m[0] * .62, m[1] * .72, m[2] * .95, 1)); c = s.tron(s.doi(lo, .42, .68, 0, .42), c, tt(mau, .42))
    nut = s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', v2, .5)), .004, .020, 1, 0); nut = s.toan('MULTIPLY', nut, s.doi(v1, .44, .58)); c = s.tron(s.toan('MULTIPLY', nut, .8), c, (.012, .008, .005, 1))
    a = s.doi(s.n('Attribute', attribute_name='sac').outputs['Fac'], 0, 1, 1 - sac, 1 + sac); c = s.tron(1., c, s.n('CombineColor', {0: a, 1: a, 2: a}).outputs[0], 'MULTIPLY')
    h = s.toan('SUBTRACT', s.toan('ADD', s.toan('MULTIPLY', v2, .55), s.toan('MULTIPLY', v1, .45)), s.toan('MULTIPLY', nut, .8)); r = s.doi(s.toan('ADD', v1, s.toan('MULTIPLY', lo, .5)), .5, 1., .46, .84)
    return s.xong(s.bs(c, r, 0, s.go(h, .55, .0022, s.go(s.anh('go-teak-cao.png', u, 'Non-Color').outputs[0], .8, q['cao'])), Specular_IOR_Level=.32), tt(mau, .72))
def vo_loang(ten, sang='#a99778', toi='#4a3a2a', reu='#6d7350', k=1.):
    """Vỏ cây già: mảng vỏ nhạt bong ra giữa vỏ sẫm, địa y, khía ngang; hợp với đèn rọi từ dưới."""
    s = N(ten); u = s.uv(); g = s.vt(); q = so_tex('vo-cay'); a = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (1, 1, .55)}).outputs[0], 6.2, 6, .62, .5); b = s.nhieu(g, 21, 5, .62, .3); d = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (1, 1, 5.)}).outputs[0], 9., 4, .6); e = s.nhieu(g, 3.1, 3, .55)
    c = s.tron(s.doi(s.toan('ADD', s.toan('MULTIPLY', a, .68), s.toan('MULTIPLY', b, .32)), .455, .535), tt(toi, k), tt(sang, k)); c = s.tron(s.doi(b, .55, .70, 0, .55), c, tt(toi, k * .8)); c = s.tron(s.doi(e, .55, .70, 0, .45), c, tt(reu, k)); c = s.tron(s.doi(d, .60, .72, 0, .5), c, tt(toi, k * .55))
    t = s.tron(1., s.anh('vo-cay-mau.png', u).outputs[0], tuple(1 / max(q['tb'][i], 1e-3) for i in range(3)) + (1,), 'MULTIPLY'); c = s.tron(.75, c, t, 'MULTIPLY'); h = s.toan('ADD', s.toan('MULTIPLY', s.doi(a, .42, .56), .55), s.toan('ADD', s.toan('MULTIPLY', b, .35), s.toan('MULTIPLY', d, -.25)))
    return s.xong(s.bs(c, .84, 0, s.go(h, .8, .006, s.go(s.anh('vo-cay-cao.png', u, 'Non-Color').outputs[0], 1., q['cao'] * .6)), Specular_IOR_Level=.18), tt(sang, .62 * k))


def ton_son(ten, mau='#1c4236', bui='#6f7568'):
    """Tôn sóng sơn xanh ngoài trời: bụi đọng, vệt nước chảy dọc, sơn bạc màu ở sống tôn."""
    s = N(ten); g = s.vt(); a = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (9, 9, .7)}).outputs[0], 1.4, 5, .62); b = s.nhieu(g, 1.3, 4, .6); d = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (34, 34, 1.1)}).outputs[0], 1., 4, .6)
    c = s.tron(s.doi(a, .40, .66), tt(mau, 1.12), tt(mau, .50)); c = s.tron(s.doi(d, .55, .74, 0, .30), c, tt(bui, .55)); c = s.tron(s.doi(b, .46, .70, 0, .35), c, tt(mau, .55))
    return s.xong(s.bs(c, s.doi(a, .35, .7, .36, .58), 0, s.go(s.nhieu(g, 60, 3), .12, .001), Specular_IOR_Level=.45), tt(mau, .85))


GO = dict(nham=(1., .0), bong=.42)
BANG = {
    # ---- vỏ nhà
    'gach': (tex, dict(anh='gach', mau='#7a5a4a', bong=.22, may=.12, tho=.34)), 'qua-tram': (tex, dict(anh='qua-tram', bong=.5, may=.035, nham=(1., .0))),
    'san-xuong-ca': (tex, dict(anh='xuong-ca', mau='#776251', bong=.42, may=.06, lop=.10, lop_n=.32)), 'da-lat': (tex, dict(anh='da-lat', mau='#9a8b72', bong=.42)), 'dat-vuon': (tex, dict(anh='dat', bong=.1)), 'dat': (tex, dict(anh='dat', bong=.1)), 'dat-xa': (tex, dict(anh='dat', k=.35, bong=.05, cao=0)),
    'san-go': (tex, dict(anh='van-san', mau='#927048', bong=.45)), 'co': (tex, dict(anh='tham', mau='#4a5a2c', bong=.1)), 'san-mai': (tex, dict(anh='san-mai', mau='#6f6354', bong=.50, lop=.42, lop_n=.13)),
    'be-tong': (tex, dict(anh='be-tong', mau='#8f8a82', bong=.25, may=.12, cao=.35)), 'be-tong-rao': (tex, dict(anh='be-tong', mau='#7a7263', bong=.2, may=.30, may_s=1.6, cao=.9)), 'mai-be-tong': (tex, dict(anh='be-tong', mau='#7d7a74', bong=.2)), 'da-vien': (tex, dict(anh='be-tong', mau='#8b857a', bong=.25)), 'da-bac': (tex, dict(anh='be-tong', mau='#6f6b66', bong=.3)), 'da-buoc': (tex, dict(anh='be-tong', mau='#8a857b', bong=.25)), 'da-cuoi': (tex, dict(anh='be-tong', mau='#6d675d', bong=.25)),
    'vua-trang': (tex, dict(anh='vua', mau='#d8d0c2', bong=.3, may=.03)), 'vua-vang': (tex, dict(anh='be-tong', mau='#a87a4a', bong=.2, cao=.25, may=.12, may_s=7.)), 'mu-tuong': (tex, dict(anh='be-tong', mau='#a29c90', bong=.2)), 'tran-den': (tex, dict(anh='vua', mau='#383633', bong=.12, may=.05, cao=.18, nham=(.3, .62))), 'diem-trong': (tex, dict(anh='vua', mau='#6f6b64')),
    'song-xam': (tex, dict(anh='vua', mau='#86827b', cao=.3)), 'song-dem': (tex, dict(anh='vua', mau='#35506d', cao=.3)), 'son-cam': (tex, dict(anh='vua', mau='#93581f', cao=.5)), 'son-dem': (tex, dict(anh='vua', mau='#1f3048', cao=.5)), 'chan-tuong': (tex, dict(anh='vua', mau='#26323d', cao=.3)),
    'ton-xanh': (son, dict(mau='#204a3a', nham=.42, kim=.0, lem=.35)), 'diem-xanh': (son, dict(mau='#153a2f', nham=.42, lem=.3)), 'diem-vien': (son, dict(mau='#1b4437', nham=.4, lem=.3)),
    # ---- sơn, kim loại, nhựa
    'thep-den': (son, dict(mau='#17181a', nham=.42, lem=.4)), 'nhua-den': (son, dict(mau='#141416', nham=.40)), 'man-hinh-den': (son, dict(mau='#050506', nham=.12, hat=0, lem=.02)), 'su-den': (son, dict(mau='#17171a', nham=.30, lop=.3)), 'long-coc': (son, dict(mau='#0c0c0c', nham=.4)), 'xam-dam': (son, dict(mau='#46474a', nham=.4)),
    'thep-xanh': (son, dict(mau='#14493d', nham=.40, lem=.3)), 'thep-cam': (tex, dict(anh='go-teak', mau='#9a6534', bong=.35, nham=(1., .1))), 'nhom': (kim_loai, dict(mau='#a9abae', nham=.30)), 'inox': (inox, {}), 'dong': (kim_loai, dict(mau='#a07a45', nham=.28)), 'nep-kinh': (son, dict(mau='#33423e', nham=.12, hat=0)),
    'xam-nhat': (son, dict(mau='#b9b7b1', nham=.42)), 'nhua-xam': (son, dict(mau='#8d8c89', nham=.45)), 'nhua-trang': (son, dict(mau='#d5d2ca', nham=.38, lem=.05)), 'luoi-xam': (tex, dict(anh='luoi-det', mau='#8a8885', bong=.3, uv=1.)), 'luoi-dem': (tex, dict(anh='luoi-det', mau='#1b2536', bong=.3)), 'kinh-mo': (son, dict(mau='#a9b2b0', nham=.2)),
    'giay': (son, dict(mau='#e3dccb', nham=.8, bong=.2)), 'nen': (son, dict(mau='#e9dcc0', nham=.5)), 'ca-phe': (son, dict(mau='#2a160b', nham=.12, hat=0)), 'su-xanh': (son, dict(mau='#66765a', nham=.28, lop=.4)), 'khung-tranh': (tex, dict(anh='go-toi', mau='#4c3322', **GO)), 'cuong-la': (son, dict(mau='#4f5c2c', nham=.55)), 'thuy-tinh-ho': (thuy_tinh, {}), 'lua': (phat, dict(mau=(1, .62, .22), w=9.)),
    'chau-xam': (tex, dict(anh='be-tong', mau='#8c8a85', bong=.3, cao=.5)), 'chau-toi': (son, dict(mau='#1f2123', nham=.52, hat=.25, hat_s=160)), 'chau-trang': (son, dict(mau='#d3cdc1', nham=.35, lop=.2)), 'chau-dong': (tex, dict(anh='be-tong', mau='#6b4c38', bong=.35, cao=.6)), 'chu-nau': (tex, dict(anh='go-toi', mau='#23130b', bong=.35)),
    # ---- gỗ
    'go-soi': (tex, dict(anh='go-soi', mau='#c9925f', lop=.12, lop_n=.25, **GO)), 'go-nau': (tex, dict(anh='go-nau', mau='#7f5231', lop=.15, lop_n=.25, **GO)), 'go-nau-sang': (tex, dict(anh='go-nau', mau='#895b30', lop=.12, lop_n=.28, **GO)), 'go-dam': (tex, dict(anh='go-toi', mau='#543421', lop=.12, lop_n=.28, **GO)), 'go-teak': (tex, dict(anh='go-teak', mau='#93704b', lop=.12, lop_n=.32, **GO)), 'go-oc-cho': (tex, dict(anh='go-nau', mau='#6f4c37', lop=.15, lop_n=.22, **GO)), 'go-cua': (tex, dict(anh='go-nau', mau='#7f4f2b', lop=.1, lop_n=.3, **GO)), 'go-bien': (tex, dict(anh='go-toi', mau='#4d2b17', **GO)), 'go-vien': (tex, dict(anh='go-teak', mau='#6f4a2c', **GO)),
    'vo-cay': (tex, dict(anh='vo-cay', mau='#8b7358', bong=.15, cao=1.)), 'vo-cay-nho': (tex, dict(anh='vo-cay', mau='#6d5843', bong=.2, cao=.35)),
}
V = lambda m, a='nhung', **k: (tex, dict(anh=a, mau=m, bong=.12, sheen=.25, may=.05, **k))
BANG.update({'vai-dem': (tex, dict(anh='nhung', mau='#141d30', bong=.10, sheen=.06, may=.05)), 'vai-reu': V('#535a30'), 'vai-reu2': V('#434a2e'), 'vai-cam': V('#a9552a'), 'vai-gach': V('#8a3f24'), 'vai-may': V('#80714f', 'vai'), 'vai-kem': V('#d2c7b3', 'vai'), 'vai-san': V('#cfbfbf', 'vai'), 'vai-be': V('#a08a63', 'vai'), 'vai-xam': V('#77746f'), 'vai-den-o': V('#2f2f30', 'vai'), 'vai-o-liu': V('#6c6a35', 'vai'), 'vai-o-liu-sang': V('#7f6d4c'), 'vai-xo': V('#7f8e70', 'vai'), 'vai-xanh': V('#3b4a5b'), 'vai-ghi': V('#8d8880'), 'vai-nau': V('#75543b', 'vai')})
BANG.update({t: (tex, dict(anh='tham', mau=m, bong=.05, sheen=.15, may=.04)) for t, m in {'tham-reu': '#747a47', 'tham-xam': '#a59e90', 'tham-dem': '#24334b', 'tham-cam': '#d37a33', 'tham-vien': '#27303a', 'tham-be': '#b5a68c', 'tham-vien2': '#62574b', 'tham-ghi': '#7d7b76'}.items()}); BANG['tham-nau'] = (tham_cu, dict(mau='#c2b5a9')); BANG['tham-day'] = (tex, dict(anh='coi', mau='#816748', bong=.1))
BANG.update({'la-cay': (la_the, dict(mau=(.8, .9, .7))), 'la-non': (la_the, dict(mau=(.9, .95, .8))), 'la-cam': (la_the, dict(mau=(1.4, .8, .55))), 'dan-may': (la_the, {}), 'day-dan': (la_the, {}), 'bien': (in_, dict(tep='bien.webp', nham=.5)), 'bien-tuong': (in_, dict(tep='bien.webp', nham=.6)), 'nen-bien': (in_, dict(tep='bien.webp', nham=.7)), 'bien-quay': (in_, dict(tep='bien.webp', nham=.5))})
BANG.update({'bong-sang': (phat, dict(mau=(1., .88, .70), w=7.)), 'bong-am': (phat, dict(mau=(1., .66, .32), w=16.)), 'day-led': (phat, dict(mau=(1., .64, .32), w=3.2)), 'long-chao': (long_chao, {}), 'chao-vai': (phat, dict(mau=(1., .54, .22), w=.24, nen='#80623c')), 'chao-sang': (phat, dict(mau=(1., .74, .46), w=2.2, nen='#e9dcc2')),
             'ti-vi': (phat, dict(mau=(1., 1., 1.), w=1.5, anh='bien.webp', nen='#050505', mat=.12)), 'man-hinh-dung': (phat, dict(mau=(1., 1., 1.), w=1.1, anh='bien.webp', nen='#050505', mat=.12))})
BANG.update({'kinh': (kinh, dict(nhan=1.5, tran=.14)), 'tam-mo': (lop_mo, {}), 'kinh-trang': (kinh, dict(mau=(.8, .82, .82), ban=.2))})


def troi_(ten):
    """Vòm trời sau hoàng hôn: xanh thẫm trên cao, sáng dịu gần chân trời, mây mỏng."""
    s=N(ten); d=s.n('VectorMath',{0:s.vt()},operation='NORMALIZE').outputs[0]; q=s.n('SeparateXYZ',{'Vector':d}); h=q.outputs[2]; may=s.nhieu(s.n('Mapping',{'Vector':d,'Scale':(2.2,2.2,7.)}).outputs[0],1.6,5,.55)
    c=s.tron(s.doi(h,.0,.42,em=True),(.20,.27,.40,1),(.050,.115,.27,1)); c=s.tron(s.doi(q.outputs[0],-1.,.6,.55,0),c,(.20,.165,.175,1)) if False else c; c=s.tron(s.doi(may,.48,.74,0,.45),c,(.16,.20,.30,1))
    return s.xong(s.n('Emission',{'Color':c,'Strength':1.}).outputs[0])
BANG.update({'troi':(troi_,{}),'nha-xa':(son,dict(mau='#23262b',nham=.8,hat=0)),'ngoi-xa':(son,dict(mau='#2a2320',nham=.7,hat=0)),'ton':(tex,dict(anh='ton',mau='#968a78',bong=.35)),'go-gian':(tex,dict(anh='go-teak',mau='#a5804f',bong=.35,nham=(1.,.08)))})
# lá trên tán: nhìn từ vài mét nên gân phụ gần như chìm, chỉ còn sống lá
BANG.update({'la-tan': (la, dict(mau='#2a4a1f', mau2='#4a7030', nham=.36, trong=.38, day=62, phu_=.16, song=.34, noi=.26)), 'la-tan-non': (la, dict(mau='#3b5f27', mau2='#66873b', nham=.38, trong=.40, day=62, phu_=.16, song=.34, noi=.26)), 'la-sung': (la, dict(mau='#1f3a1b', mau2='#35572a', nham=.32, trong=.30, day=62, phu_=.14, song=.32, noi=.24))})
BANG.update({'la-dam': (la, dict(mau='#1f3a1b', mau2='#35572a', nham=.34, trong=.30)), 'la-cay': (la, dict(mau='#2c4f1f', mau2='#4c7430', nham=.40, trong=.38)), 'la-non': (la, dict(mau='#3f6428', mau2='#6d8d3c', nham=.42, trong=.40)), 'la-cam': (la, dict(mau='#8a3b1c', mau2='#5d7a2f', nham=.40, trong=.38)),
             'la-chuoi': (la, dict(mau='#3b6526', mau2='#5f8a38', nham=.38, trong=.45)), 'la-co': (la, dict(mau='#2f5222', mau2='#5b7f38', nham=.45, trong=.35)), 'la-tre': (la, dict(mau='#4a6a2a', mau2='#7d9543', nham=.48, trong=.42)), 'la-leo': (la, dict(mau='#2d5022', mau2='#5e7f35', nham=.36, trong=.36, day=48, phu_=.16, song=.34, noi=.26)), 'la-vuon': (la, dict(mau='#3a5524', mau2='#66803a', nham=.42, trong=.42)),
             'than-tre': (son, dict(mau='#6f7a3c', nham=.42, hat=0, lem=.3)), 'day-thung': (tex, dict(anh='vai', mau='#a88c62', bong=.12, uv=.12, cao=1., may=.10)), 'soi-may': (son, dict(mau='#c79a5b', nham=.48, hat=0, lem=.35))})
def su(ten, mau, nham=.16, lom=.10):
    """Sứ tráng men: lớp men bóng, sần rất nhẹ, mép men mỏng ngả màu đất."""
    s = N(ten); o = s.toa(); k = s.nhieu(o, 26, 3, .55); c = s.tron(s.doi(k, .4, .72, 0, .35), mau, tt(mau, .72)); g = s.go(s.nhieu(o, 90, 2), lom, .0006); return s.xong(s.bs(c, s.doi(k, .3, .7, nham, nham + .12), 0, g, Specular_IOR_Level=.55, Coat_Weight=.35, Coat_Roughness=.08), tt(mau, .95))
def giay_sach(ten, mau='#d9cfb8'):
    """Ruột sách: vạch từng tờ giấy theo chiều dày."""
    s = N(ten); o = s.toa(); v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (6, 6, 2600)}).outputs[0], 1, 2, .6); return s.xong(s.bs(s.tron(s.doi(v, .35, .65), tt(mau, .72), tt(mau, 1.05)), .85, 0, s.go(v, .35, .0004), Specular_IOR_Level=.2), tt(mau))
def nuoc_(ten):
    s = N(ten); lp = s.n('LightPath'); return s.xong(s.n('MixShader', {0: s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), 1: s.n('BsdfGlass', {'Color': (.97, .985, .97, 1), 'Roughness': 0., 'IOR': 1.33}).outputs[0], 2: s.n('BsdfTransparent', {'Color': (.95, .97, .95, 1)}).outputs[0]}).outputs[0])
def vanh_(ten):
    """Vành logo chuyển màu theo UV -1..1."""
    s = N(ten); u = s.n('Mapping', {'Vector': s.uv(), 'Location': (.5, .5, 0), 'Scale': (.5, .5, 1)}).outputs[0]; return s.xong(s.bs(s.anh('in-vanh.png', u, lap='EXTEND').outputs[0], .42, 0, s.go(s.nhieu(s.toa(), 500, 2), .08, .0004)))
BANG.update({
    'nhom-xam': (nhom_min, {}), 'nhom-toi': (nhom_min, dict(mau='#86929f', nham=.36)), 'phim': (son, dict(mau='#17181a', nham=.52, hat=.05)), 'man-hinh-toi': (son, dict(mau='#040405', nham=.07, hat=0, lem=.0)),
    'su-den': (su, dict(mau='#141416')), 'su-xanh': (su, dict(mau='#5f7156')), 'su-kem': (su, dict(mau='#cfc6b4')), 'ca-phe': (son, dict(mau='#1d0f07', nham=.06, hat=0, lem=0)), 'ca-phe-bot': (son, dict(mau='#4f2a11', nham=.22, hat=.25, hat_s=900, lem=.75)),
    'giay-sach': (giay_sach, {}), 'bia-0': (son, dict(mau='#38423b', nham=.55)), 'bia-1': (son, dict(mau='#cbbd9b', nham=.6)), 'bia-2': (son, dict(mau='#8f4d2a', nham=.55)), 'bia-3': (son, dict(mau='#212a3a', nham=.5)), 'bia-den': (son, dict(mau='#1b1b1c', nham=.55, hat=.3, hat_s=700)), 'in-bia': (in_, dict(tep='in-bia.png', nham=.5)),
    'nuoc': (nuoc_, {}), 'soi-chau': (tex, dict(anh='be-tong', mau='#6e675c', bong=.25)), 'dan-may-dac': (son, dict(mau='#b98a4c', nham=.6)), 'toc-den': (phat, dict(mau=(1., .52, .16), w=150.)), 'kinh-tru': (thuy_tinh, {}), 'kinh-bong': (vo_bong, {}), 'kinh-ong': (son, dict(mau='#0a0d14', nham=.03, hat=0, lem=0, lop=1.)),
    'long-chao-san': (son, dict(mau='#1d1a16', nham=.5)), 'day-vai': (son, dict(mau='#1a1a1b', nham=.75, hat=.3, hat_s=1500)), 'chao-vai-trong': (phat, dict(mau=(1., .66, .34), w=1.6, nen='#b8955f')), 'vai-vien': (tex, dict(anh='vai', mau='#8b6d45', bong=.1)), 'chao-sang-duoi': (phat, dict(mau=(1., .80, .54), w=3.2, nen='#e9dcc2')),
    'soi-than': (son, dict(mau='#1b1c1f', nham=.30, lop=.5, hat=.05)), 'than-may': (son, dict(mau='#2c2d2f', nham=.45, hat=.2, hat_s=900)), 'man-ngam': (phat, dict(mau=(1., 1., 1.), w=1.1, anh='in-dung-phim.png', nen='#050505', mat=.12)),
    'logo-cam': (son, dict(mau='#d9652c', nham=.42, hat=.06)), 'logo-xanh': (son, dict(mau='#4f6d2b', nham=.42, hat=.06)), 'logo-chu': (son, dict(mau='#33302a', nham=.45, hat=.06)), 'logo-la': (son, dict(mau='#67753f', nham=.45, hat=.1)), 'logo-gan': (son, dict(mau='#20260f', nham=.6, hat=0)), 'logo-vanh': (vanh_, {}),
    'in-nui': (in_, dict(tep='in-nui.png', nham=.7, bong=.2)), 'dong-la': (kim_loai, dict(mau='#b5762f', nham=.36)),
    'in-ap-phich': (in_, dict(tep='in-ap-phich.png', nham=.62, bong=.25)), 'in-tranh': (in_, dict(tep='in-tranh.png', nham=.75, bong=.2)), 'in-bang': (in_, dict(tep='in-bang.png', nham=.14, bong=.5)), 'ti-vi': (phat, dict(mau=(1., 1., 1.), w=1.45, anh='in-tivi.png', nen='#050505', mat=.10)), 'man-hinh-dung': (phat, dict(mau=(1., 1., 1.), w=1.2, anh='in-dung-phim.png', nen='#050505', mat=.12))})
BANG.update({'van-san-go': (tex, dict(anh='go-teak', mau='#7f6446', bong=.45, may=.14, may_s=.6, nham=(1., -.04), sac=.24, tho=.10, lop=.22, lop_n=.30)), 'go-gian': (go_tho, dict(mau='#8f6a42')), 'vo-cay': (vo_loang, {}), 'vo-cay-nho': (tex, dict(anh='vo-cay', mau='#7d674c', bong=.2, cao=.35)), 'ton-xanh': (ton_son, {}), 'gach-vp': (tex, dict(anh='gach', mau='#6a4c3c', k=.70, bong=.2, may=.12, tho=.30)), 'la-kho': (la, dict(mau='#6b4a24', mau2='#8f7038', nham=.6, trong=.15))})
def lay(ten):
    """Vật liệu Blender theo tên; tạo khi cần."""
    if ten not in _kho:
        if ten not in BANG: raise KeyError('chưa có vật liệu ' + ten)
        f, k = BANG[ten]; _kho[ten] = f(ten, **k)
    return _kho[ten]
def quen(): _kho.clear()
