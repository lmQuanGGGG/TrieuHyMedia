# -*- coding: utf-8 -*-
"""Vật liệu Cycles viết bằng nút. Màu công ty cho dưới dạng sRGB, đổi sang tuyến tính ở đây."""
import bpy, os

MAU = dict(reu='#123A32', cam='#C6572B', xam='#AAB79A', do='#B23F35', dem='#0E2338', giay='#F4F1EA')
DAM = {MAU[q] for q in ('reu', 'cam', 'xam', 'do', 'dem')}
_kho = {}
HINH = os.environ.get('TEX', '/tmp/tex')
CHAM = bool(os.environ.get('CHAM'))      # CHAM=1: tính đủ vân cho cả tia dội (để đối chiếu)


def tt(h, a=1.0, k=1.0):
    """#rrggbb -> tuyến tính RGBA, nhân k."""
    if not isinstance(h, str):
        return (*[c * k for c in h[:3]], a)
    if h in DAM:                    # nắng làm sơn sáng hơn mã màu, nên hạ trước để trong nắng nhìn ra đúng màu công ty
        k *= .62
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


# ---------------------------------------------------------------- kiến trúc
@nho
def tuong_vua():
    """Vữa vôi giấy ấm, vết trét tay rất nhẹ (ảnh cao độ tự sinh phủ trọn tường: X -2..17, Z 0..3,4). Tường hông đi theo Y, lấy đoạn khác của ảnh."""
    s = N('tuong-vua')
    g = s.n('NewGeometry').outputs['Position']
    m = s.n('Mapping', {'Vector': g, 'Location': (2 / 19, 0, 0), 'Scale': (1 / 19, 1 / 19, 1 / 3.4)})
    sep = s.n('SeparateXYZ', {'Vector': m.outputs[0]})
    hong = s.toan('MULTIPLY', s.toan('LESS_THAN', sep.outputs[1], -.0003), .37)
    u = s.toan('ADD', s.toan('SUBTRACT', sep.outputs[0], sep.outputs[1]), hong)
    uv = s.n('CombineXYZ', {'X': u, 'Y': sep.outputs[2]}).outputs[0]
    h = s.anh('vua-tuong.png', uv, 'Non-Color').outputs[0]
    t1 = s.nhieu(g, 1.1, 4, .55)
    t2 = s.nhieu(g, 9, 5, .6)
    hat = s.nhieu(g, 420, 3, .6)
    min_ = s.nhieu(g, 60, 4, .6)
    mau = s.tron(s.doi(t1, .3, .72), '#EDE8DD', '#F6F2EA')
    mau = s.tron(s.doi(h, .25, .75, .0, .55), mau, '#F7F4EE')
    mau = s.tron(s.doi(t2, .58, .8, 0, .28), mau, '#E2DACB')
    # cát mịn trong vữa nằm ở màu, vì độ nổi cỡ này bị bước khử hạt xoá mất; chỗ bay miết kỹ thì nhẵn, chỗ miết vội thì sạn
    san = s.doi(s.nhieu(g, 3.3, 4, .6), .36, .66, .16, 1.)
    mau = s.tron(s.toan('MULTIPLY', s.doi(min_, .42, .72, 0, .34), san), mau, '#DDD4C4')
    mau = s.tron(s.toan('MULTIPLY', s.doi(s.nhieu(g, 210, 2, .5), .47, .76, 0, .36), san), mau, '#D6CCBA')
    cao = s.toan('ADD', s.toan('MULTIPLY', h, 1.0), s.toan('MULTIPLY', min_, .05))
    b1 = s.go(cao, 1., .0118)
    b2 = s.go(hat, .36, .0006, b1)
    return s.xong(s.bs(mau, s.doi(t2, .3, .7, .78, .92), 0, b2, Specular_IOR_Level=.3), '#F0EBE1')


@nho
def son_tuong(mau='#EFEBE1', nham=.45):
    s = N('son')
    g = s.n('NewGeometry').outputs['Position']
    return s.xong(s.bs(mau, nham, 0, s.go(s.nhieu(g, 90, 3), .06, .001)), mau)


@nho
def go_oc_cho():
    """Gỗ óc chó đặc: vòng năm tính trong không gian 3D nên vân liền từ mặt trên sang cạnh trước."""
    s = N('go-oc-cho')
    g = s.n('NewGeometry').outputs['Position']
    a = s.n('Attribute', attribute_name='thanh')             # mỗi thanh gỗ ghép một số ngẫu nhiên (3 kênh)
    r = s.n('SeparateXYZ', {'Vector': a.outputs['Vector']})
    p = s.n('VectorMath', {0: g, 1: s.n('VectorMath', {0: a.outputs['Vector'], 1: (37, 0, 0)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    q = s.n('SeparateXYZ', {'Vector': p})
    # tim gỗ nằm dưới tấm ván, lượn dọc theo thân
    dai = s.n('Mapping', {'Vector': p, 'Scale': (.55, 2.2, 2.2)}).outputs[0]
    uon = s.toan('MULTIPLY', s.toan('SUBTRACT', s.nhieu(dai, 1, 1.2, .4), .5), .10)
    uon2 = s.toan('MULTIPLY', s.toan('SUBTRACT', s.nhieu(s.n('Mapping', {'Vector': p, 'Scale': (1.7, 10, 10)}).outputs[0], 1, 2, .5), .5), .012)
    y = s.toan('ADD', s.toan('ADD', q.outputs[1], s.toan('MULTIPLY', s.toan('SUBTRACT', r.outputs[1], .5), .16)), uon)
    z = s.toan('ADD', s.toan('ADD', q.outputs[2], s.toan('ADD', -.60, s.toan('MULTIPLY', r.outputs[2], .14))), uon2)
    d = s.toan('SQRT', s.toan('ADD', s.toan('MULTIPLY', y, y), s.toan('MULTIPLY', z, z)))
    vong = s.nhieu(None, 1, 3, .62, 0, '1D', s.toan('MULTIPLY', d, 260))
    vong = s.doi(vong, .28, .74)
    soc = s.nhieu(s.n('Mapping', {'Vector': p, 'Scale': (1.6, 46, 46)}).outputs[0], 1, 4, .62)
    to = s.nhieu(s.n('Mapping', {'Vector': p, 'Scale': (.8, 6, 6)}).outputs[0], 1, 3, .5)
    lo = s.nhieu(s.n('Mapping', {'Vector': p, 'Scale': (28, 900, 900)}).outputs[0], 1, 2, .6)
    m1 = s.doc(vong, [(0, '#38271D'), (.42, '#553C2B'), (.72, '#6E5039'), (1, '#856549')])
    m2 = s.tron(s.doi(soc, .35, .7, 0, .75), m1, s.doc(vong, [(0, '#2A1C15'), (1, '#5F4431')]))
    m3 = s.tron(s.doi(to, .42, .72, 0, .55), m2, '#85664C', 'SOFT_LIGHT')
    m3 = s.tron(s.toan('MULTIPLY', r.outputs[0], .38), m3, '#46352B', 'MULTIPLY')
    m4 = s.tron(s.doi(lo, .62, .78, 0, .55), m3, '#1E120C')
    nh = s.toan('ADD', s.doi(vong, 0, 1, .40, .33), s.doi(lo, .6, .8, 0, .2))
    cao = s.toan('SUBTRACT', s.toan('MULTIPLY', vong, .25), s.doi(lo, .6, .8, 0, 1))
    return s.xong(s.bs(m4, nh, 0, s.go(cao, .16, .0005), Specular_IOR_Level=.45, Coat_Weight=.12, Coat_Roughness=.28), '#543D2E')


@nho
def san_xuong_ca():
    s = N('san-xuong-ca')
    g = s.n('NewGeometry').outputs['Position']
    m = s.n('Mapping', {'Vector': g, 'Scale': (1 / 1.44, 1 / 1.44, 1)}).outputs[0]
    c = s.anh('san-mau.png', m).outputs[0]
    h = s.anh('san-cao.png', m, 'Non-Color').outputs[0]
    v = s.nhieu(s.n('Mapping', {'Vector': g, 'Scale': (3, 3, 3)}).outputs[0], 3, 4)
    return s.xong(s.bs(c, s.doi(v, .3, .7, .36, .5), 0, s.go(h, .35, .0012)), '#946D48')


@nho
def sat_den():
    """Sắt đen sơn tĩnh điện, lấm tấm, mòn nhẹ ở cạnh."""
    s = N('sat-den')
    o = s.toa()
    n = s.nhieu(o, 380, 3, .6)
    k = s.nhieu(o, 14, 4, .6)
    c = s.tron(s.doi(k, .5, .75, 0, .5), '#1B1B1C', '#2A2826')
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(ge, .53, .60, 0, .35), c, '#5A544D')
    return s.xong(s.bs(c, s.doi(k, .3, .7, .42, .6), .25, s.go(n, .12, .0004)))


# ---------------------------------------------------------------- đồ vật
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
def men(mau='#EFE6D2', nham=.13, me=None):
    """Men nung trên sắt, có lượn sóng nhẹ và chỗ sứt lộ sắt gỉ (thuộc tính 'sut' 0..1 theo đỉnh)."""
    s = N('men')
    o = s.toa()
    k = s.nhieu(o, 7, 4, .6)
    c = s.tron(s.doi(k, .4, .78, 0, .3), mau, tt(mau, 1, .8))
    lo = s.nhieu(o, 130, 3, .6)
    c = s.tron(s.doi(lo, .73, .78, 0, .5), c, '#7B6A50')
    b = s.go(s.nhieu(o, 16, 3), .10, .003, s.go(s.nhieu(o, 170, 2), .03, .0006))
    m1 = s.bs(c, s.doi(k, .3, .75, nham, nham + .12), 0, b, Specular_IOR_Level=.55, Coat_Weight=.35, Coat_Roughness=.06)
    a = s.n('Attribute', attribute_name='sut').outputs['Fac']
    n1 = s.nhieu(o, 95, 4, .62)
    n2 = s.nhieu(o, 420, 3, .6)
    f = s.toan('ADD', a, s.toan('MULTIPLY', s.toan('SUBTRACT', n1, .5), .9))
    sut = s.doi(f, .50, .54)
    vien = s.doi(f, .42, .50)
    gi = s.tron(s.doi(n2, .35, .7), '#2A201A', '#6B3B22')
    m2 = s.bs(gi, .62, .35, s.go(n2, .3, .0008))
    c2 = s.bs(s.tron(s.doi(n2, .4, .6), '#3A332B', '#54483A'), .5, 0, b)
    r = s.n('MixShader', {0: vien, 1: m1, 2: c2}).outputs[0]
    return s.xong(s.n('MixShader', {0: sut, 1: r, 2: m2}).outputs[0])


@nho
def kinh(mau='#FAFCFB', nham=.0, ior=1.47):
    s = N('kinh')
    g = s.n('BsdfGlass', {'Color': mau, 'Roughness': nham, 'IOR': ior}).outputs[0]
    t = s.n('BsdfTransparent', {'Color': tt(mau, 1, .93)}).outputs[0]
    lp = s.n('LightPath')
    f = s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])
    return s.xong(s.n('MixShader', {0: f, 1: g, 2: t}).outputs[0])


@nho
def phim_loc(mau, bong=.04):
    """Mặt tấm phim lọc màu: trong suốt có màu nên nắng xuyên qua hắt màu lên tường, mặt phản chiếu nhẹ, xước mờ.
    Tấm có hai mặt nên mỗi mặt chỉ mang căn bậc hai của màu."""
    s = N('phim-loc-' + mau.strip('#'))
    o = s.toa()
    b = s.go(s.nhieu(o, 5, 1), .045, .006)
    q = tuple(c ** .5 for c in tt(mau)[:3]) + (1,)
    t = s.n('BsdfTransparent', {'Color': q}).outputs[0]
    gl = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': bong, 'Normal': b}).outputs[0]
    f = s.n('Fresnel', {'IOR': 1.36, 'Normal': b}).outputs[0]
    lp = s.n('LightPath')
    f = s.toan('MULTIPLY', f, s.toan('SUBTRACT', 1, lp.outputs['Is Shadow Ray']))
    x = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (12, 420, 420), 'Rotation': (0, 0, .5)}).outputs[0], 1, 3, .7)
    mo = s.n('BsdfTranslucent', {'Color': tt(mau), 'Normal': b}).outputs[0]                    # xước, bụi: bắt nắng rất nhẹ
    t = s.n('MixShader', {0: s.toan('ADD', .02, s.doi(x, .64, .82, 0, .07)), 1: t, 2: mo}).outputs[0]
    return s.xong(s.n('MixShader', {0: f, 1: t, 2: gl}).outputs[0])


@nho
def mep_phim(mau):
    """Cạnh cắt của tấm phim lọc: ánh sáng dồn ra mép nên đậm và rực hơn mặt."""
    s = N('mep-phim-' + mau.strip('#'))
    c = tt(mau)
    d = tuple(min(1, 1.15 * x ** 1.35) for x in c[:3]) + (1,)
    p = s.bs(d, .25, 0, None, Specular_IOR_Level=.5)
    t = s.n('BsdfTranslucent', {'Color': d}).outputs[0]
    return s.xong(s.n('MixShader', {0: .5, 1: p, 2: t}).outputs[0])


@nho
def man_hinh(tep, sang=1.0, nham=.12):
    """Màn hình đang chiếu: phát sáng theo ảnh (đã bù đường cong màu), mặt kính phản chiếu mờ."""
    s = N('man-' + tep)
    im = s.anh(tep, s.n('TexCoord').outputs['UV'], lap='EXTEND', mau='Linear Rec.709' if tep.endswith('.exr') else 'sRGB').outputs[0]
    e = s.n('Emission', {'Color': im, 'Strength': sang}).outputs[0]
    p = s.bs('#020203', nham, 0, None, Specular_IOR_Level=.16)
    return s.xong(s.n('AddShader', {0: e, 1: p}).outputs[0])


@nho
def vai(mau, nham=.9, soi=900):
    s = N('vai')
    o = s.toa()
    k = s.nhieu(o, 40, 3)
    n = s.nhieu(o, soi, 2, .7)
    c = s.tron(s.doi(k, .35, .75, 0, .4), mau, tt(mau, 1, .7))
    return s.xong(s.bs(c, nham, 0, s.go(n, .35, .0006), Sheen_Weight=.25, Specular_IOR_Level=.2))


@nho
def da_thuoc(mau='#22332C', nham=.52):
    """Da thuộc bọc: hạt da mịn, chỗ cầm bóng hơn."""
    s = N('da-thuoc')
    o = s.toa()
    k = s.nhieu(o, 24, 4, .6)
    v = s.n('TexVoronoi', {'Vector': o, 'Scale': 900.}, feature='DISTANCE_TO_EDGE').outputs[0]
    c = s.tron(s.doi(k, .4, .75, 0, .55), mau, tt(mau, 1, .55))
    ph = s.go(s.doi(v, 0, .25), .30, .0004)
    return s.xong(s.bs(c, s.doi(k, .3, .75, nham - .1, nham + .1), 0, ph, Specular_IOR_Level=.45))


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
def long_(mau, nham=.05, dac=60., ior=1.35, trong=.6):
    """Chất lỏng gần đục: cà phê, sữa đặc."""
    s = N('long')
    return s.xong(s.bs(mau, nham, 0, None, Specular_IOR_Level=.5, Subsurface_Weight=trong, Subsurface_Radius=(.004, .003, .002), Subsurface_Scale=1.0))


@nho
def go_oc_cho_nho():
    """Gỗ óc chó cho đồ nhỏ, vân theo trục X của vật."""
    return go_sang('#7A5232', '#472C1B', .4, 'x')


@nho
def mat_so(tep):
    s = N('mat-so')
    im = s.anh(tep, s.n('TexCoord').outputs['UV'], lap='EXTEND').outputs[0]
    return s.xong(s.bs(im, .35, 0, None, Coat_Weight=1.0, Coat_Roughness=.02, Specular_IOR_Level=.3))


@nho
def vo_dua():
    """Vỏ dừa xanh: xanh ngả vàng, thớ dọc mờ, vết thâm nâu, chấm li ti, xước mảnh do va chạm."""
    s = N('vo-dua')
    o = s.toa()
    k = s.nhieu(o, 8, 5, .62)
    d = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (120, 120, 6)}).outputs[0], 1, 4, .68)
    d2 = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (30, 30, 3)}).outputs[0], 1, 3, .6)
    v = s.nhieu(o, 30, 5, .7)
    ch = s.nhieu(o, 420, 2, .5)
    x = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (260, 26, 40), 'Rotation': (.5, .4, .8)}).outputs[0], 1, 3, .7)
    z = s.n('SeparateXYZ', {'Vector': o}).outputs[2]
    c = s.tron(s.doi(k, .30, .74), '#546B2C', '#83964A')
    c = s.tron(s.doi(d2, .40, .75, 0, .45), c, '#93A25A')
    c = s.tron(s.doi(d, .44, .74, 0, .42), c, '#445B27')
    c = s.tron(s.doi(z, .01, .085, 0, .50), c, '#9C9C55')
    c = s.tron(s.doi(z, -.055, -.088, 0, .45), c, '#8B8A4E')
    c = s.tron(s.doi(v, .60, .72, 0, .62), c, '#75603A')
    c = s.tron(s.doi(ch, .68, .74, 0, .45), c, '#6C5A34')
    c = s.tron(s.doi(x, .70, .78, 0, .40), c, '#A89C66')
    ph = s.go(d, .16, .0010, s.go(k, .28, .004, s.go(v, .10, .0015)))
    return s.xong(s.bs(c, s.toan('ADD', s.doi(k, .3, .75, .36, .54), s.doi(v, .6, .72, 0, .15)), 0, ph, Specular_IOR_Level=.42, Coat_Weight=.08, Coat_Roughness=.32))


@nho
def xo_dua():
    """Mặt gọt: xơ dừa non trắng ngà, thớ chạy theo nhát dao, chỗ khô ngả nâu nhạt."""
    s = N('xo-dua')
    o = s.toa()
    d = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (330, 330, 26)}).outputs[0], 1, 4, .7)
    t = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (90, 90, 9)}).outputs[0], 1, 3, .6)
    k = s.nhieu(o, 14, 3, .5)
    c = s.tron(s.doi(d, .36, .70), '#F3ECD9', '#D8C7A2')
    c = s.tron(s.doi(t, .50, .74, 0, .50), c, '#C3A878')
    c = s.tron(s.doi(k, .52, .74, 0, .20), c, '#CDB991')
    return s.xong(s.bs(c, .74, 0, s.go(d, .55, .0011, s.go(t, .35, .0016)), Specular_IOR_Level=.3), '#EBE0C8')


@nho
def vo_non():
    """Lớp ngay dưới vỏ xanh: vàng lục nhạt."""
    s = N('vo-non')
    o = s.toa()
    d = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (300, 300, 30)}).outputs[0], 1, 3, .6)
    return s.xong(s.bs(s.tron(s.doi(d, .3, .7), '#C9CC8E', '#A9B26A'), .6, 0, s.go(d, .3, .0008), Specular_IOR_Level=.3))


@nho
def ong_giay(m1, m2):
    """Ống hút giấy sọc chéo."""
    s = N('ong-giay')
    u = s.n('SeparateXYZ', {'Vector': s.n('TexCoord').outputs['UV']})
    f = s.toan('FRACT', s.toan('ADD', s.toan('MULTIPLY', u.outputs[0], 44), s.toan('MULTIPLY', u.outputs[1], 1)))
    c = s.tron(s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', f, .5)), .20, .23), m2, m1)
    return s.xong(s.bs(c, .6, 0, None, Specular_IOR_Level=.3))


@nho
def lua(mau):
    s = N('lua')
    o = s.toa()
    n = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (60, 900, 900)}).outputs[0], 1, 2, .6)
    p = s.bs(mau, .38, 0, s.go(n, .12, .0004), Sheen_Weight=.4, Specular_IOR_Level=.5, Anisotropic=.5)
    t = s.n('BsdfTranslucent', {'Color': tt(mau, 1, 1.3)}).outputs[0]
    return s.xong(s.n('MixShader', {0: .15, 1: p, 2: t}).outputs[0])


@nho
def ca_phe():
    s = N('ca-phe')
    return s.xong(s.bs('#1D0E07', .05, 0, None, Specular_IOR_Level=.5))
