# -*- coding: utf-8 -*-
"""Vật liệu Cycles viết bằng nút cho phim trường. Lớp N và vài món đồ nhỏ chép từ cảnh kệ đồ nghề."""
import math
import bpy, os

MAU = dict(reu="#123A32", cam="#C6572B", xam="#AAB79A", do="#B23F35", dem="#0E2338", giay="#F4F1EA")
_kho = {}
HINH = os.environ.get('TEX', '/tmp/tex')
CHAM = bool(os.environ.get('CHAM'))      # CHAM=1: tính đủ vân cho cả tia dội (để đối chiếu)


def tt(h, a=1.0, k=1.0):
    """#rrggbb -> tuyến tính RGBA, nhân k."""
    if not isinstance(h, str):
        return (*[c * k for c in h[:3]], a)
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c], a)


class N:
    """Viết nút cho gọn."""
    def __init__(s, ten):
        s.m = bpy.data.materials.new(ten)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial')

    def n(s, kieu, vao=None, **kw):
        x = s.t.nodes.new('ShaderNode' + kieu)
        for k, v in kw.items():
            setattr(x, k, v)
        for k, v in (vao or {}).items():
            s.noi(v, x.inputs[k])
        return x

    def noi(s, v, i):
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, i)
        elif isinstance(v, bpy.types.Node):
            s.t.links.new(v.outputs[0], i)
        else:
            if i.type == 'RGBA' and isinstance(v, str):
                v = tt(v)
            i.default_value = v

    def toan(s, op, a, b=None, c=None, kep=False):
        x = s.t.nodes.new('ShaderNodeMath')
        x.operation = op
        x.use_clamp = kep
        for i, v in enumerate((a, b, c)):
            if v is not None:
                s.noi(v, x.inputs[i])
        return x.outputs[0]

    def tron(s, f, a, b, kieu='MIX'):
        x = s.t.nodes.new('ShaderNodeMix')
        x.data_type = 'RGBA'
        x.blend_type = kieu
        x.clamp_factor = True
        s.noi(f, x.inputs[0])
        s.noi(a, x.inputs[6])
        s.noi(b, x.inputs[7])
        return x.outputs[2]

    def doi(s, v, a, b, c=0.0, d=1.0, em=False):
        x = s.t.nodes.new('ShaderNodeMapRange')
        x.clamp = True
        if em:
            x.interpolation_type = 'SMOOTHSTEP'
        for i, q in enumerate((v, a, b, c, d)):
            s.noi(q, x.inputs[i])
        return x.outputs[0]

    def doc(s, v, moc, kieu='LINEAR'):
        x = s.t.nodes.new('ShaderNodeValToRGB')
        x.color_ramp.interpolation = kieu
        e = x.color_ramp.elements
        while len(e) > 1:
            e.remove(e[0])
        for i, (p, c) in enumerate(moc):
            q = e[0] if i == 0 else e.new(p)
            q.position = p
            q.color = tt(c) if isinstance(c, str) else (c if len(c) == 4 else (*c, 1))
        s.noi(v, x.inputs[0])
        return x.outputs[0]

    def toa(s, kieu='Object', sc=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
        c = s.t.nodes.new('ShaderNodeTexCoord')
        m = s.t.nodes.new('ShaderNodeMapping')
        s.t.links.new(c.outputs[kieu], m.inputs[0])
        m.inputs['Location'].default_value = loc
        m.inputs['Rotation'].default_value = rot
        m.inputs['Scale'].default_value = sc
        return m.outputs[0]

    def nhieu(s, vec, sc=5., ct=3., rg=.5, meo=0., kieu='3D', w=None):
        x = s.t.nodes.new('ShaderNodeTexNoise')
        x.noise_dimensions = kieu
        if vec is not None:
            s.noi(vec, x.inputs['Vector'])
        if w is not None:
            s.noi(w, x.inputs['W'])
        x.inputs['Scale'].default_value = sc
        x.inputs['Detail'].default_value = ct
        x.inputs['Roughness'].default_value = rg
        x.inputs['Distortion'].default_value = meo
        return x.outputs[0]

    def anh(s, tep, vec=None, mau='sRGB', lap='REPEAT', loc='Cubic'):
        x = s.t.nodes.new('ShaderNodeTexImage')
        p = tep if os.path.isabs(tep) else os.path.join(HINH, tep)
        x.image = bpy.data.images.load(p, check_existing=True)
        x.image.colorspace_settings.name = mau
        x.extension = lap
        x.interpolation = loc
        if vec is not None:
            s.noi(vec, x.inputs[0])
        return x

    def go(s, cao, manh=.2, cach=.001, them=None):
        b = s.t.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = manh
        b.inputs['Distance'].default_value = cach
        s.noi(cao, b.inputs['Height'])
        if them is not None:
            s.noi(them, b.inputs['Normal'])
        return b.outputs[0]

    def canh(s, r=.002, mau_=4):
        """0 ở mặt phẳng, tăng dần tới gờ cạnh: so pháp tuyến đã vát với pháp tuyến thật."""
        b = s.t.nodes.new('ShaderNodeBevel')
        b.samples = mau_
        b.inputs['Radius'].default_value = r
        d = s.n('VectorMath', {0: b.outputs[0], 1: s.n('NewGeometry').outputs['True Normal']}, operation='DOT_PRODUCT').outputs[1]
        return s.toan('SUBTRACT', 1., d)

    def bs(s, mau, nham=.5, kim=0., phap=None, **kw):
        p = s.t.nodes.new('ShaderNodeBsdfPrincipled')
        s.noi(mau, p.inputs['Base Color'])
        s.noi(nham, p.inputs['Roughness'])
        s.noi(kim, p.inputs['Metallic'])
        if phap is not None:
            s.noi(phap, p.inputs['Normal'])
        for k, v in kw.items():
            s.noi(v, p.inputs[k.replace('_', ' ')])
        return p.outputs[0]

    def xong(s, sh, xa=None):
        """xa: màu phẳng dùng cho tia dội (không phải tia từ máy), khỏi tính vân ở nơi không ai thấy nên dựng nhanh hơn."""
        if xa is not None and not CHAM:
            d = s.n('BsdfDiffuse', {'Color': xa}).outputs[0]
            sh = s.n('MixShader', {0: s.n('LightPath').outputs['Is Camera Ray'], 1: d, 2: sh}).outputs[0]
        s.t.links.new(sh, s.out.inputs[0])
        return s.m


def nho(ham):
    """Nhớ vật liệu theo tham số để không tạo trùng."""
    def f(*a, **k):
        q = (ham.__name__, a, tuple(sorted(k.items())))
        if q not in _kho:
            _kho[q] = ham(*a, **k)
        return _kho[q]
    return f


# ---------------------------------------------------------------- đồ vật (chép từ kệ đồ nghề)
@nho
def son_bong(mau, nham=.3, go=0., bui=.0, coat=0., kim=0., lang=0.):
    """Sơn, nhựa mờ, men: màu + lấm nhẹ + xước mảnh."""
    s = N('son-' + str(mau).strip('#'))
    o = s.toa()
    k = s.nhieu(o, 11, 4, .6)
    x = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (6, 160, 90), 'Rotation': (.3, .5, .2)}).outputs[0], 1, 3, .6)
    c = s.tron(s.doi(k, .35, .75, 0, .16 + bui), mau, tt(mau, 1, .62))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .3, .75, -.03, .07), s.doi(x, .6, .75, 0, .08)))
    ph = s.go(s.nhieu(o, 300, 3), max(go, .015), .0005)
    kw = dict(Coat_Weight=coat, Coat_Roughness=.12) if coat else {}
    if lang:
        kw['Sheen_Weight'] = lang
    return s.xong(s.bs(c, nh, kim, ph, **kw))


@nho
def dong_thau(nham=.24, cu=.5):
    """Đồng thau cũ: vàng ấm, xỉn trong hốc, tay cầm làm bóng ở gờ."""
    s = N('dong-thau')
    o = s.toa()
    k = s.nhieu(o, 28, 5, .62)
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (14, 14, 900)}).outputs[0], 1, 2, .5)
    c = s.tron(s.doi(k, .42, .74, 0, cu), '#AA8D5E', '#65533A')
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(ge, .40, .47, .75, 0), c, '#33271A')
    c = s.tron(s.doi(ge, .53, .60, 0, .6), c, '#CDB586')
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .35, .75, -.04, .2), s.doi(v, .4, .7, 0, .06)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .05, .0003)))


@nho
def thep(mau='#B9B9B6', nham=.22, xuoc=(900, 14, 14)):
    s = N('thep')
    o = s.toa()
    k = s.nhieu(o, 22, 4, .6)
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': xuoc}).outputs[0], 1, 3, .55)
    c = s.tron(s.doi(k, .45, .8, 0, .4), mau, tt(mau, 1, .6))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .35, .75, -.03, .14), s.doi(v, .4, .7, 0, .07)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .06, .0003)))


@nho
def cao_su(mau='#161616', nham=.62):
    s = N('cao-su')
    o = s.toa()
    k = s.nhieu(o, 30, 4)
    return s.xong(s.bs(s.tron(s.doi(k, .4, .75, 0, .5), mau, '#2C2B2A'), s.doi(k, .3, .7, nham - .05, nham + .1), 0, s.go(s.nhieu(o, 500, 2), .08, .0004)))


@nho
def giay(mau='#F3EEE2', day=.12, soi=.10):
    """Giấy: khuếch tán, hơi trong, sợi mịn."""
    s = N('giay')
    o = s.toa()
    k = s.nhieu(o, 14, 3)
    c = s.tron(s.doi(k, .4, .75, 0, .35), mau, tt(mau, 1, .9))
    b = s.go(s.nhieu(o, 700, 3, .6), soi, .0003, s.go(s.nhieu(o, 7, 2), .10, .004))
    p = s.bs(c, .82, 0, b, Specular_IOR_Level=.25)
    t = s.n('BsdfTranslucent', {'Color': c, 'Normal': b}).outputs[0]
    return s.xong(s.n('MixShader', {0: day, 1: p, 2: t}).outputs[0])


@nho
def giay_in(tep, day=.10, nham=.8, bong=.25, nen=None):
    """Giấy có hình in hoặc vẽ (ảnh tự sinh), theo UV."""
    s = N('in-' + tep)
    im = s.anh(tep, s.n('TexCoord').outputs['UV'], lap='EXTEND').outputs[0]
    o = s.toa()
    b = s.go(s.nhieu(o, 700, 3, .6), .08, .0003, s.go(s.nhieu(o, 7, 2), .10, .004))
    p = s.bs(im, nham, 0, b, Specular_IOR_Level=bong)
    t = s.n('BsdfTranslucent', {'Color': im, 'Normal': b}).outputs[0]
    return s.xong(s.n('MixShader', {0: day, 1: p, 2: t}).outputs[0])


@nho
def mep_giay(mau='#EFE8D8', dam=.55):
    """Cạnh một tập giấy: sọc từng tờ."""
    s = N('mep-giay')
    o = s.toa()
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (3, 3, 2600)}).outputs[0], 1, 3, .7)
    v2 = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (5, 5, 420)}).outputs[0], 1, 2, .6)
    c = s.tron(s.doi(v, .42, .68, 0, dam), mau, tt(mau, 1, .5))
    c = s.tron(s.doi(v2, .55, .75, 0, .45), c, tt(mau, 1, .45))
    return s.xong(s.bs(c, .85, 0, s.go(s.toan('ADD', v, v2), .5, .0006), Specular_IOR_Level=.2))


@nho
def go_sang(mau1='#B98A5A', mau2='#8E6238', nham=.45, truc='x'):
    """Gỗ sáng cho thẻ, bút chì, chân đế nhỏ."""
    s = N('go-sang')
    sc = dict(x=(4, 90, 90), y=(90, 4, 90), z=(90, 90, 4))[truc]
    o = s.toa()
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': sc}).outputs[0], 1, 4, .65)
    w = s.nhieu(o, 9, 3)
    c = s.tron(s.doi(v, .32, .72), mau1, mau2)
    c = s.tron(s.doi(w, .45, .8, 0, .3), c, tt(mau2, 1, .7))
    return s.xong(s.bs(c, s.doi(v, .3, .7, nham, nham + .15), 0, s.go(v, .15, .0004)))


@nho
def van_ep(mau1='#B8956A', mau2='#A17C50', nham=.55, truc='x'):
    """Ván ép bạch dương của hộp kê: vân nhạt, lỗ gỗ li ti, vết bẩn tay và gờ cạnh mòn."""
    s = N('van-ep-' + mau1.strip('#'))
    f = lambda a, b, c: dict(x=(a, b, c), y=(b, a, c), z=(b, c, a))[truc]
    o = s.toa()
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': f(1.6, 22, 22)}).outputs[0], 1, 4, .55, .6)
    l = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': f(14, 420, 420)}).outputs[0], 1, 2, .6)
    k = s.nhieu(o, 5.5, 5, .65)
    c = s.tron(s.doi(v, .36, .66), mau1, mau2)
    c = s.tron(s.doi(l, .60, .74, 0, .28), c, tt(mau2, 1, .45))
    c = s.tron(s.doi(k, .50, .78, 0, .55), c, tt('#5F4A33'))
    c = s.tron(s.toan('MULTIPLY', s.doi(s.canh(.004), .05, .35), s.doi(s.nhieu(o, 60, 3, .6), .35, .6, .15, .75)), c, tt('#4A3826'))
    return s.xong(s.bs(c, s.doi(k, .3, .75, nham, nham + .15), 0, s.go(l, .12, .0003), Specular_IOR_Level=.35), tt(mau1, 1, .85))


@nho
def kinh_fresnel(mau=(1., .71, .42), manh=3.2):
    """Thấu kính nấc của đèn đang sáng: giữa nóng, vành nấc sáng tối xen kẽ. Chỉ máy quay và mặt bóng thấy."""
    s = N('kinh-fresnel')
    o = s.toa()
    r = s.n('VectorMath', {0: s.n('VectorMath', {0: o, 1: (1, 1, 0)}, operation='MULTIPLY').outputs[0]}, operation='LENGTH').outputs[1]
    g = s.doi(r, .0, .088, 1., .20, True)
    v = s.toan('SINE', s.toan('MULTIPLY', r, 2 * math.pi / .0080))
    e = s.toan('MULTIPLY', s.toan('MULTIPLY', g, s.doi(v, -1, 1, .62, 1.12)), manh)
    lp = s.n('LightPath')
    e = s.toan('MULTIPLY', e, s.toan('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']))
    m = s.xong(s.n('Emission', {'Color': s.tron(g, (mau[0], mau[1] * .82, mau[2] * .62, 1), (*mau, 1)), 'Strength': e}).outputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


@nho
def la_cay(m1='#2C4A28', m2='#567A3C', trong=.26):
    """Lá xanh bóng nhẹ: gân giữa sáng, gân bên mờ cong về mũi, mặt dưới nhạt, mỗi lá một sắc."""
    s = N('la')
    x = s.n('SeparateXYZ', {'Vector': s.n('TexCoord').outputs['UV']})
    u, g = x.outputs[0], s.toan('ABSOLUTE', s.toan('SUBTRACT', x.outputs[1], .5))
    ov = s.n('ObjectInfo').outputs['Random']
    o = s.toa()
    k = s.nhieu(o, 34, 4, .6)
    f = s.toan('FRACT', s.toan('ADD', s.toan('SUBTRACT', s.toan('MULTIPLY', u, 11), s.toan('MULTIPLY', s.toan('POWER', g, .8), 7.5)), s.toan('MULTIPLY', k, .35)))
    gan = s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', f, .5)), .40, .5, 0, 1, True)          # 1 ở đúng đường gân bên
    c = s.tron(s.doi(k, .28, .76), m1, m2)
    c = s.tron(s.toan('MULTIPLY', gan, .34), c, '#87A463')
    c = s.tron(s.doi(g, .008, .040, .85, 0), c, '#A9BE84')
    c = s.tron(s.toan('MULTIPLY', ov, .42), c, '#6F9148')
    c = s.tron(s.doi(u, .90, 1.0, 0, .45), c, '#A79A58')
    sau = s.n('NewGeometry').outputs['Backfacing']
    c = s.tron(s.toan('MULTIPLY', sau, .45), c, '#8FA874')
    cao = s.toan('ADD', s.toan('MULTIPLY', gan, -.55), s.doi(g, 0, .05, -1, 0))
    ph = s.go(cao, .45, .0011, s.go(k, .18, .0022))
    p = s.bs(c, s.doi(k, .3, .7, .30, .44), 0, ph, Specular_IOR_Level=.5, Coat_Weight=.12, Coat_Roughness=.22)
    t = s.n('BsdfTranslucent', {'Color': s.tron(.55, c, '#9CBB4E'), 'Normal': ph}).outputs[0]
    return s.xong(s.n('MixShader', {0: trong, 1: p, 2: t}).outputs[0], '#4A6B38')


@nho
def cuong_la():
    """Cuống: gốc nhạt, lên cao đậm dần."""
    s = N('cuong-la')
    z = s.n('SeparateXYZ', {'Vector': s.toa()}).outputs[2]
    c = s.doc(s.doi(z, 0, .13), [(0, '#B4BF92'), (.25, '#87A062'), (1, '#4F7038')])
    d = s.nhieu(s.n('Mapping', {'Vector': s.toa(), 'Scale': (500, 500, 30)}).outputs[0], 1, 2)
    return s.xong(s.bs(c, .42, 0, s.go(d, .2, .0005), Specular_IOR_Level=.45), '#7C9658')


@nho
def dat_trong():
    s = N('dat')
    o = s.toa()
    n = s.nhieu(o, 160, 5, .7)
    return s.xong(s.bs(s.doc(n, [(.3, '#1C140E'), (.6, '#3A2A1D'), (.8, '#6A5743')]), .95, 0, s.go(n, 1, .004)))


@nho
def gom(mau='#B9BBAA', nham=.55):
    """Gốm mờ có hạt."""
    s = N('gom')
    o = s.toa()
    k = s.nhieu(o, 9, 4)
    h = s.nhieu(o, 260, 2, .6)
    c = s.tron(s.doi(k, .35, .75, 0, .35), mau, tt(mau, 1, .75))
    c = s.tron(s.doi(h, .66, .72, 0, .6), c, '#6E6654')
    return s.xong(s.bs(c, s.doi(k, .3, .7, nham - .08, nham + .1), 0, s.go(s.nhieu(o, 60, 3), .12, .001), Specular_IOR_Level=.45))


@nho
def kinh(mau='#FAFCFB', nham=.0, ior=1.47, thang=0.):
    """thang: phần nhìn xuyên thẳng không khúc xạ, cho ly nước khỏi tối sầm trong phòng tối."""
    s = N('kinh')
    g = s.n('BsdfGlass', {'Color': mau, 'Roughness': nham, 'IOR': ior}).outputs[0]
    t = s.n('BsdfTransparent', {'Color': tt(mau, 1, .93)}).outputs[0]
    if thang:
        g = s.n('MixShader', {0: thang, 1: g, 2: t}).outputs[0]
    lp = s.n('LightPath')
    f = s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])
    return s.xong(s.n('MixShader', {0: f, 1: g, 2: t}).outputs[0])


@nho
def kinh_mong(mau='#F2F7F4'):
    """Thành cốc mỏng: nhìn xuyên thẳng, viền sẫm hơn, phản chiếu theo góc. Không bẻ hình như khối kính đặc."""
    s = N('kinh-mong')
    f = s.n('Fresnel', {'IOR': 1.5}).outputs[0]
    c = s.n('LayerWeight', {'Blend': .5}).outputs['Facing']
    t = s.n('BsdfTransparent', {'Color': s.tron(s.doi(c, .80, 1.0), tt(mau), tt('#F1F6F3'))}).outputs[0]
    g = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': .06}).outputs[0]
    f = s.toan('MINIMUM', f, .34)                                      # mép cốc soi căn phòng tối nên chặn lại, không thì thành hai vạch đen
    lp = s.n('LightPath')
    f = s.toan('MULTIPLY', f, s.toan('SUBTRACT', 1., s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])))
    return s.xong(s.n('MixShader', {0: f, 1: t, 2: g}).outputs[0])


@nho
def ca_phe():
    s = N('ca-phe')
    return s.xong(s.bs('#1D0E07', .05, 0, None, Specular_IOR_Level=.5))


# ---------------------------------------------------------------- phim trường
def tron_sh(s, f, a, b):
    return s.n('MixShader', {0: f, 1: a, 2: b}).outputs[0]


@nho
def be_tong():
    """Sàn bê tông mài: ba ảnh phủ trọn phòng (X -5..5, Y -8..4), thêm hạt cát mịn tính bằng nút."""
    s = N('be-tong')
    g = s.n('NewGeometry').outputs['Position']
    uv = s.n('Mapping', {'Vector': g, 'Location': (.5, 8 / 12, 0), 'Scale': (.1, 1 / 12, 0)}).outputs[0]
    c = s.anh('san-mau.png', uv, lap='EXTEND').outputs[0]
    r = s.anh('san-nham.png', uv, 'Non-Color', 'EXTEND').outputs[0]
    h = s.anh('san-cao.png', uv, 'Non-Color', 'EXTEND').outputs[0]
    m = s.nhieu(g, 260, 3, .7)
    v = s.nhieu(g, 38, 4, .65)
    c = s.tron(s.doi(m, .55, .78, 0, .28), c, tt('#2B2A28'))
    c = s.tron(s.doi(m, .22, .40, .20, 0), c, tt('#B5B0A6'))
    c = s.tron(1., c, (.50, .49, .48, 1), 'MULTIPLY')
    nh = s.toan('ADD', r, s.doi(v, .3, .72, -.05, .09))
    b = s.go(m, .08, .0005, s.go(h, .6, .0030))
    return s.xong(s.bs(c, nh, 0, b, Specular_IOR_Level=.46), (.085, .082, .077, 1))


@nho
def gach_son(truc='x', dam=1.0):
    """Tường gạch sơn xám than. truc: 'x' cho tường chạy theo X, 'y' cho tường chạy theo Y."""
    s = N('gach-son-' + truc)
    g = s.n('NewGeometry').outputs['Position']
    x = s.n('SeparateXYZ', {'Vector': g})
    uv = s.n('CombineXYZ', {'X': s.toan('DIVIDE', x.outputs[0 if truc == 'x' else 1], 2.76), 'Y': s.toan('DIVIDE', x.outputs[2], 2.70)}).outputs[0]
    c = s.anh('gach-mau.png', uv).outputs[0]
    r = s.anh('gach-nham.png', uv, 'Non-Color').outputs[0]
    h = s.anh('gach-cao.png', uv, 'Non-Color').outputs[0]
    to = s.nhieu(g, .55, 4, .6)                                             # mảng loang lớn để không lộ ô lặp
    v = s.nhieu(g, 5, 4, .6)
    m = s.nhieu(g, 300, 2, .6)
    c = s.tron(1., c, s.doc(to, [(.30, (.62, .63, .66)), (.55, (.92, .92, .92)), (.75, (1.18, 1.15, 1.10))]), 'MULTIPLY')
    c = s.tron(s.doi(x.outputs[2], .55, .0, 0, .55), c, s.tron(s.doi(v, .35, .65), tt('#26262A'), tt('#5C5850')))   # chân tường bẩn
    c = s.tron(1., c, (.80 * dam, .80 * dam, .80 * dam, 1), 'MULTIPLY')
    b = s.go(m, .16, .0006, s.go(h, 1., .0085))
    return s.xong(s.bs(c, s.toan('ADD', r, s.doi(v, .3, .7, -.06, .08)), 0, b, Specular_IOR_Level=.42), (.047 * dam, .048 * dam, .050 * dam, 1))


@nho
def son_toi(mau='#17181A', nham=.8):
    """Trần, dầm sơn đen mờ."""
    s = N('son-toi')
    g = s.n('NewGeometry').outputs['Position']
    k = s.nhieu(g, 3, 5, .62)
    n = s.nhieu(g, 70, 3, .6)
    c = s.tron(s.doi(k, .35, .75, 0, .6), mau, tt('#2B2B2B'))
    return s.xong(s.bs(c, nham, 0, s.go(n, .25, .0015), Specular_IOR_Level=.3), mau)


@nho
def giay_phong(mau='#123A32'):
    """Phông giấy cuộn: mờ, sợi mịn, vài vệt nhấn và vết giày rất nhẹ ở phần trải sàn."""
    s = N('giay-phong')
    g = s.n('NewGeometry').outputs['Position']
    k = s.nhieu(g, 1.6, 4, .55)
    f = s.nhieu(g, 900, 2, .7)
    m = s.nhieu(g, 60, 4, .65)
    z = s.n('SeparateXYZ', {'Vector': g}).outputs[2]
    c = s.tron(s.doi(k, .3, .7), tt(mau, 1, .80), tt(mau, 1, .96))
    c = s.tron(s.doi(f, .55, .8, 0, .25), c, tt(mau, 1, 1.35))
    bui = s.toan('MULTIPLY', s.doi(z, .06, .0, 0, 1), s.doi(s.nhieu(g, 4.5, 6, .72), .55, .80, 0, .20))
    c = s.tron(bui, c, tt('#5E6A60'))
    ph = s.go(f, .12, .0003, s.go(m, .16, .0016))
    return s.xong(s.bs(c, s.doi(k, .3, .7, .74, .86), 0, ph, Specular_IOR_Level=.28), tt(mau, 1, .88))


@nho
def vai_boc(mau='#C6572B', soi=.0025, sang=1.0):
    """Vải bọc ghế dệt thô: từng búi sợi cỡ 2,5 mm, nhấp nhô thật dưới ánh xiên, chỗ hay chạm ngả màu."""
    s = N('vai-boc-' + mau.strip('#'))
    o = s.toa()
    w = s.nhieu(o, 60, 2, .5)
    p = s.n('VectorMath', {0: o, 1: s.n('VectorMath', {0: s.n('TexNoise', {'Vector': o, 'Scale': 90., 'Detail': 2.}).outputs[1], 1: (.0012, .0012, .0012)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    v = s.n('TexVoronoi', {'Vector': p, 'Scale': 1 / soi, 'Randomness': .75}, feature='F1')
    f = s.nhieu(o, 1500, 2, .7)
    k = s.nhieu(o, 5.5, 4, .6)
    bui = s.doi(v.outputs['Distance'], .05, .75, 1, 0)
    a, b, d = tt(mau, 1, .60 * sang), tt(mau, 1, .96 * sang), tt(mau, 1, .30 * sang)
    c = s.tron(s.doi(k, .28, .74), a, b)
    sep = s.n('SeparateColor', {'Color': v.outputs['Color']}).outputs[0]
    c = s.tron(s.doi(sep, .0, 1., .0, .22), c, tt('#E3A17C', 1, .75 * sang))                 # sợi pha sáng tối
    c = s.tron(s.doi(bui, .0, .55, .72, 0), c, d)
    c = s.tron(s.doi(f, .5, .8, 0, .25), c, tt('#D98A5E', 1, sang))
    cao = s.toan('ADD', bui, s.toan('MULTIPLY', f, .22))
    ph = s.go(cao, .70, .0011, s.go(k, .10, .01))
    return s.xong(s.bs(c, .93, 0, ph, Specular_IOR_Level=.16, Sheen_Weight=.30, Sheen_Roughness=.45, Sheen_Tint=tt('#E9B08D')), tt(mau, 1, .72 * sang))


@nho
def vai_tho(mau='#8D8F86', co=.0016, tuong=.35, nham=.92, lan=.25, loang=.66):
    """Vải canvas, vải dù: sợi ngang dọc đan nhau. loang: chỗ bẩn sẫm còn bao nhiêu phần màu gốc (1 là vải mới)."""
    s = N('vai-tho-' + str(mau).strip('#'))
    o = s.toa()
    x = s.n('SeparateXYZ', {'Vector': o})
    a = s.n('TexWave', {'Vector': o, 'Scale': .5 / co / 3.14159, 'Distortion': 1.2, 'Detail': 1.5, 'Detail Scale': 3.}, bands_direction='X').outputs[1]
    b = s.n('TexWave', {'Vector': o, 'Scale': .5 / co / 3.14159, 'Distortion': 1.2, 'Detail': 1.5, 'Detail Scale': 3.}, bands_direction='Z').outputs[1]
    k = s.nhieu(o, 9, 4, .6)
    n = s.nhieu(o, 420, 2, .7)
    t = s.toan('MULTIPLY', a, b)
    c = s.tron(s.doi(k, .3, .75), mau, tt(mau, 1, loang))
    c = s.tron(s.toan('MULTIPLY', t, tuong), c, tt(mau, 1, .45))
    return s.xong(s.bs(c, nham, 0, s.go(s.toan('ADD', t, s.toan('MULTIPLY', n, .5)), .45, .0006), Sheen_Weight=lan, Specular_IOR_Level=.2), tt(mau, 1, .8) if isinstance(mau, str) else mau)


@nho
def vai_chao(trong='#F2D9B0'):
    """Chao vải lanh của đèn cây: sợi ngang dọc, màu ngà. Ánh sáng xuyên qua do lớp phát sáng riêng lo."""
    return vai_tho('#D9CBB0', .0021, .5)


@nho
def sat_son(mau='#1B1C1E', nham=.42, kim=.15, moi='#8A8781', xuoc=.5):
    """Sắt sơn: màu, bụi, xước dọc, tróc ở gờ cạnh lộ kim loại."""
    s = N('sat-son-' + str(mau).strip('#'))
    o = s.toa()
    k = s.nhieu(o, 7, 5, .6)
    x = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (6, 260, 130), 'Rotation': (.4, .3, .7)}).outputs[0], 1, 3, .6)
    y = s.nhieu(o, 70, 4, .65)
    h = s.nhieu(o, 420, 2, .6)
    c = s.tron(s.doi(k, .38, .74, 0, .16), mau, tt('#5A564F'))
    ge = s.canh(.0022)
    tr = s.toan('MULTIPLY', s.doi(ge, .06, .32), s.doi(y, .47, .57))                       # tróc ở cạnh
    tr = s.toan('MAXIMUM', tr, s.doi(y, .765, .78, 0, .7))                                 # vài đốm tróc
    tr = s.toan('MAXIMUM', tr, s.toan('MULTIPLY', s.doi(x, .72, .78), xuoc * .8))
    c = s.tron(tr, c, moi)
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .3, .75, -.04, .12), s.toan('MULTIPLY', tr, -.08)))
    return s.xong(s.bs(c, nh, s.toan('ADD', kim, s.toan('MULTIPLY', tr, .7)), s.go(h, .10, .0004)), mau)


@nho
def nhom_xuoc(mau='#A9AAA8', nham=.33, doc='z'):
    """Nhôm, thép mạ dùng lâu: vệt mài dọc, xỉn từng mảng."""
    sc = dict(x=(5, 260, 260), y=(260, 5, 260), z=(260, 260, 5))[doc]
    s = N('nhom-' + doc)
    o = s.toa()
    k = s.nhieu(o, 9, 5, .62)
    v = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': sc}).outputs[0], 1, 3, .6)
    c = s.tron(s.doi(k, .40, .78, 0, .55), mau, tt(mau, 1, .45))
    c = s.tron(s.doi(v, .60, .80, 0, .35), c, tt(mau, 1, 1.25))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .35, .75, -.05, .20), s.doi(v, .4, .7, -.03, .07)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .10, .0004)), tt(mau, 1, .7))


@nho
def nhua(mau='#141416', nham=.48, hat=.10):
    s = N('nhua-' + str(mau).strip('#'))
    o = s.toa()
    k = s.nhieu(o, 18, 4, .6)
    h = s.nhieu(o, 700, 2, .6)
    c = s.tron(s.doi(k, .4, .78, 0, .35), mau, tt('#4B4945'))
    return s.xong(s.bs(c, s.doi(k, .3, .75, nham - .05, nham + .12), 0, s.go(h, hat, .0004)), mau)


@nho
def bang_keo(mau='#C6572B', do_=.0):
    """Băng keo vải: mặt mờ có sợi dệt ngang, mép sờn sẫm."""
    s = N('bang-keo-' + mau.strip('#'))
    o = s.toa()
    a = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (900, 60, 900)}).outputs[0], 1, 2, .6)
    k = s.nhieu(o, 26, 4, .65)
    c = s.tron(s.doi(k, .32, .76, .0, .5 + do_), mau, tt(mau, 1, .5))
    c = s.tron(s.doi(s.nhieu(o, 9, 5, .7), .54, .74, 0, .35 + do_), c, tt('#4A4640'))
    return s.xong(s.bs(c, s.doi(a, .3, .7, .56, .72), 0, s.go(a, .30, .0006, s.go(k, .2, .001)), Specular_IOR_Level=.35), mau)


@nho
def bao_cat(mau='#1A1B1D'):
    """Vải dù dày của bao cát: thô, bụi, bạc ở gờ."""
    s = N('bao-cat-' + mau.strip('#'))
    o = s.toa()
    v = s.n('TexVoronoi', {'Vector': o, 'Scale': 620.}, feature='F1').outputs[0]
    k = s.nhieu(o, 11, 5, .65)
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(k, .38, .76, 0, .55), mau, tt('#5B574F'))
    c = s.tron(s.doi(ge, .52, .62, 0, .35), c, tt('#6A665E'))
    return s.xong(s.bs(c, .80, 0, s.go(v, .4, .0007), Sheen_Weight=.15, Specular_IOR_Level=.3), mau)


@nho
def da(mau='#A9783F', nham=.6):
    """Da lộn của găng tay, bao: mềm, ngả bẩn ở nếp."""
    s = N('da-' + mau.strip('#'))
    o = s.toa()
    k = s.nhieu(o, 22, 5, .65)
    v = s.n('TexVoronoi', {'Vector': o, 'Scale': 700.}, feature='DISTANCE_TO_EDGE').outputs[0]
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(k, .32, .74), mau, tt(mau, 1, .45))
    c = s.tron(s.doi(ge, .48, .38, 0, .7), c, tt('#33241A'))
    return s.xong(s.bs(c, nham, 0, s.go(s.doi(v, 0, .3), .3, .0005, s.go(k, .3, .002)), Sheen_Weight=.25, Specular_IOR_Level=.3), mau)


@nho
def phat(mau, manh, ten='', chi_may=False, hai=False):
    """Mặt phát sáng. chi_may: chỉ máy quay thấy (đèn thật lo phần rọi)."""
    s = N('phat-' + ten)
    e = s.n('Emission', {'Color': (*mau, 1), 'Strength': manh}).outputs[0]
    if not hai:
        d = s.n('BsdfDiffuse', {'Color': (.05, .05, .05, 1)}).outputs[0]
        e = tron_sh(s, s.n('NewGeometry').outputs['Backfacing'], e, d)
    if chi_may:
        lp = s.n('LightPath')
        f = s.toan('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray'])
        e = tron_sh(s, f, s.n('BsdfTransparent').outputs[0], e)
    m = s.xong(e)
    m.cycles.emission_sampling = 'NONE' if chi_may else 'FRONT'
    return m


@nho
def man_xam(manh=.42):
    """Màn hình: xám nhạt đều khi bật (trang tự đặt ảnh thật vào), mặt kính đen khi tắt."""
    s = N('man-xam')
    e = s.n('Emission', {'Color': (.90, .95, 1., 1), 'Strength': manh}).outputs[0]
    p = s.bs('#050506', .22, 0, None, Specular_IOR_Level=.35)
    m = s.xong(s.n('AddShader', {0: e, 1: p}).outputs[0])
    m.cycles.emission_sampling = 'FRONT'
    return m


@nho
def kinh_troi(manh=.40, roi=7.):
    """Ô kính mờ bụi của cửa sổ cao: phát ánh trời xanh dịu, trên sáng dưới tối, bụi bám góc ô. manh: độ sáng máy nhìn thấy, roi: độ sáng rọi vào phòng."""
    s = N('kinh-troi')
    g = s.n('NewGeometry')
    x = s.n('SeparateXYZ', {'Vector': g.outputs['Position']})
    k = s.nhieu(g.outputs['Position'], 2.6, 5, .65)
    b = s.nhieu(g.outputs['Position'], 60, 4, .7)
    c = s.doc(s.doi(x.outputs[2], 2.2, 3.95), [(0, (.20, .31, .47)), (.5, (.30, .45, .66)), (1, (.40, .57, .82))])
    c = s.tron(s.doi(k, .35, .72, 0, .45), c, (.16, .22, .30, 1))
    c = s.tron(s.doi(b, .52, .75, 0, .30), c, (.12, .15, .19, 1))
    e = s.n('Emission', {'Color': c, 'Strength': s.toan('ADD', roi, s.toan('MULTIPLY', s.n('LightPath').outputs['Is Camera Ray'], manh - roi))}).outputs[0]
    d = s.bs('#11161C', .25, 0, None)
    m = s.xong(s.n('AddShader', {0: e, 1: d}).outputs[0])
    m.cycles.emission_sampling = 'FRONT_BACK'
    return m


@nho
def tham(mau='#8E977F'):
    """Thảm dệt phẳng: hàng sợi ngang dày, hai sắc."""
    s = N('tham')
    o = s.toa()
    h = s.n('TexWave', {'Vector': o, 'Scale': 52., 'Distortion': .8, 'Detail': 2., 'Detail Scale': 6.}, bands_direction='Y').outputs[1]
    d = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (240, 40, 240)}).outputs[0], 1, 3, .7)
    k = s.nhieu(o, 3.5, 5, .65)
    c = s.tron(s.doi(d, .32, .70), tt(mau, 1, .62), tt(mau, 1, .30))
    c = s.tron(s.doi(k, .40, .75, 0, .5), c, tt('#5B5E50', 1, .5))
    c = s.tron(s.doi(h, .0, .35, .55, 0), c, tt('#2A2C26'))
    return s.xong(s.bs(c, .95, 0, s.go(s.toan('ADD', h, s.toan('MULTIPLY', d, .6)), .7, .0022), Sheen_Weight=.2, Specular_IOR_Level=.12), tt(mau, 1, .42))


@nho
def men_su(mau='#D9D4C6', nham=.16):
    """Gốm men bóng của ly cà phê: men loang nhẹ, chấm sắt."""
    s = N('men-su-' + mau.strip('#'))
    o = s.toa()
    k = s.nhieu(o, 16, 4, .6)
    h = s.nhieu(o, 380, 2, .6)
    c = s.tron(s.doi(k, .35, .75, 0, .35), mau, tt(mau, 1, .72))
    c = s.tron(s.doi(h, .69, .74, 0, .7), c, '#5E4C38')
    return s.xong(s.bs(c, s.doi(k, .3, .75, nham, nham + .1), 0, s.go(k, .06, .002), Coat_Weight=.3, Coat_Roughness=.08), mau)
