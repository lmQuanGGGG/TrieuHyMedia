# -*- coding: utf-8 -*-
"""Vật liệu Cycles viết bằng nút. Màu cho dưới dạng sRGB, đổi sang tuyến tính ở đây. Ảnh vân do hinh_ve.py sinh ra (biến TEX)."""
import bpy, os

MAU = dict(reu='#123A32', cam='#C6572B', xam='#AAB79A', do='#B23F35', dem='#0E2338', giay='#F4F1EA')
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
        if sc == (1, 1, 1) and loc == (0, 0, 0) and rot == (0, 0, 0):
            return c.outputs[kieu]
        m = s.t.nodes.new('ShaderNodeMapping')
        s.t.links.new(c.outputs[kieu], m.inputs[0])
        m.inputs['Location'].default_value = loc
        m.inputs['Rotation'].default_value = rot
        m.inputs['Scale'].default_value = sc
        return m.outputs[0]

    def anhxa(s, vec, sc=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
        return s.n('Mapping', {'Vector': vec, 'Scale': sc, 'Location': loc, 'Rotation': rot}).outputs[0]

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

    def thuoc(s, ten, ra='Vector'):
        return s.n('Attribute', attribute_name=ten).outputs[ra]

    def tach(s, v):
        return s.n('SeparateXYZ', {'Vector': v}).outputs

    def xong(s, sh, xa=None):
        """xa: màu phẳng cho tia dội khuếch tán (không phải tia từ máy hay tia phản chiếu), khỏi tính vân nơi không ai thấy."""
        if xa is not None and not CHAM:
            d = s.n('BsdfDiffuse', {'Color': xa}).outputs[0]
            sh = s.n('MixShader', {0: s.n('LightPath').outputs['Is Diffuse Ray'], 1: sh, 2: d}).outputs[0]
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


# ================================================================ kiến trúc
@nho
def gach_nung():
    """Gạch nung cũ: mỗi viên một sắc (thuộc tính 'gach'), từ đất nung tới nâu cháy; mặt rỗ, hạt cát, mép bám vữa. Hình khối viên gạch là khối thật."""
    s = N('gach-nung')
    g = s.n('NewGeometry').outputs['Position']
    r = s.tach(s.thuoc('gach'))
    mep = s.thuoc('mep', 'Fac')
    p = s.n('VectorMath', {0: g, 1: s.n('VectorMath', {0: s.thuoc('gach'), 1: (3.1, 5.3, 7.7)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    n1 = s.nhieu(p, 8, 5, .64)
    n2 = s.nhieu(p, 42, 6, .70)
    n3 = s.nhieu(p, 230, 4, .66)
    n4 = s.nhieu(p, 850, 3, .62)
    c = s.doc(r[0], [(0, '#5E382B'), (.16, '#6D4333'), (.36, '#7A4C39'), (.60, '#855540'), (.78, '#8F614A'), (.88, '#6A4033'), (.95, '#4E332B'), (1, '#43302B')])
    c = s.tron(s.doi(n1, .32, .70, 0, .55), c, '#97705A')
    c = s.tron(s.doi(n1, .60, .30, 0, .50), c, '#5A392D')
    c = s.tron(s.doi(n2, .50, .72, 0, .60), c, '#573628')
    c = s.tron(s.doi(n3, .58, .74, 0, .50), c, '#AD8A72')
    c = s.tron(s.doi(n3, .42, .28, 0, .55), c, '#4A2E24')
    c = s.tron(s.doi(n4, .66, .76, 0, .60), c, '#33211A')
    bam = s.toan('MULTIPLY', s.doi(mep, 0, .30, 1, 0), s.doi(n2, .40, .62))
    c = s.tron(s.toan('MULTIPLY', bam, .60), c, '#85776A')
    c = s.tron(s.toan('MULTIPLY', s.doi(n1, .54, .74), s.doi(r[1], .64, 1, 0, .48)), c, '#A79A8B')      # vệt muối trắng ở vài viên
    ph = s.go(n4, .42, .0008, s.go(n3, .75, .0016, s.go(n2, .70, .0034)))
    return s.xong(s.bs(c, s.doi(n2, .3, .7, .80, .96), 0, ph, Specular_IOR_Level=.25), '#74503F')


@nho
def vua_mach():
    s = N('vua-mach')
    g = s.n('NewGeometry').outputs['Position']
    n1, n2, n3 = s.nhieu(g, 6, 4, .6), s.nhieu(g, 90, 4, .65), s.nhieu(g, 700, 3, .6)
    c = s.tron(s.doi(n1, .3, .7), '#5E544A', '#7A6E61')
    c = s.tron(s.doi(n3, .55, .75, 0, .5), c, '#3F3832')
    return s.xong(s.bs(c, .95, 0, s.go(n3, .5, .0010, s.go(n2, .7, .0030)), Specular_IOR_Level=.2), '#6A6055')


@nho
def go(tep='go-oc', sang=1.0, nham=.0, bong=.42, xa='#4E382A', manh=.35, phu=0., nhuom=None):
    """Gỗ có lớp dầu mờ: màu và bề mặt từ ảnh vân tự sinh, UV theo mét. Thuộc tính 'thanh' (tuỳ chọn) đổi sắc từng thanh."""
    s = N('go-' + tep)
    uv = s.toa('UV')
    r = s.tach(s.thuoc('thanh'))
    c = s.anh(tep + '.png', uv).outputs[0]
    b = s.n('SeparateColor', {'Color': s.anh(tep + '-be-mat.png', uv, 'Non-Color').outputs[0]}).outputs
    k = s.toan('ADD', sang * .90, s.toan('MULTIPLY', r[0], sang * .22))
    c = s.n('HueSaturation', {'Color': c, 'Saturation': .90}).outputs[0]
    c = s.n('VectorMath', {0: c, 1: s.n('CombineXYZ', {0: k, 1: k, 2: k}).outputs[0]}, operation='MULTIPLY').outputs[0]
    if nhuom:
        c = s.tron(.5, c, nhuom, 'MULTIPLY')
    o = s.nhieu(s.n('NewGeometry').outputs['Position'], 7, 4, .6)
    nh = s.toan('ADD', s.toan('ADD', b[0], nham), s.doi(o, .3, .7, -.05, .07))
    kw = dict(Coat_Weight=phu, Coat_Roughness=.24) if phu else {}
    return s.xong(s.bs(c, nh, 0, s.go(b[1], manh, .0005), Specular_IOR_Level=bong, **kw), xa)


@nho
def go_mat_ban():
    """Mặt bàn óc chó phủ dầu: ảnh vân 0,38 mm mỗi điểm, có vệt lau, chỗ tì tay, vòng đáy cốc rất nhạt."""
    s = N('go-mat-ban')
    uv = s.toa('UV')
    g = s.n('NewGeometry').outputs['Position']
    c = s.anh('go-ban.png', uv, lap='EXTEND').outputs[0]
    b = s.n('SeparateColor', {'Color': s.anh('go-ban-be-mat.png', uv, 'Non-Color', 'EXTEND').outputs[0]}).outputs
    c = s.tron(1., s.n('HueSaturation', {'Color': c, 'Saturation': .88}).outputs[0], (.88, .88, .88, 1), 'MULTIPLY')
    bui = s.nhieu(g, 1500, 2, .5)
    nh = s.toan('ADD', b[0], s.doi(bui, .62, .8, -.02, .16))
    ph = s.go(b[1], .32, .0004, s.go(s.nhieu(s.anhxa(g, (.8, 5, 5)), 2, 3), .05, .004))
    return s.xong(s.bs(c, nh, 0, ph, Specular_IOR_Level=.46, Coat_Weight=.10, Coat_Roughness=.22), '#5B412F')


@nho
def go_san():
    """Thanh sàn sồi hun khói phủ sơn mờ; mỗi thanh nghiêng rất nhẹ nên phản chiếu gãy theo từng thanh."""
    s = N('san-soi')
    uv = s.toa('UV')
    r = s.tach(s.thuoc('thanh'))
    c = s.anh('go-san.png', uv).outputs[0]
    b = s.n('SeparateColor', {'Color': s.anh('go-san-be-mat.png', uv, 'Non-Color').outputs[0]}).outputs
    k = s.toan('ADD', .60, s.toan('MULTIPLY', r[0], .30))
    c = s.n('VectorMath', {0: c, 1: s.n('CombineXYZ', {0: k, 1: s.toan('MULTIPLY', k, .97), 2: s.toan('MULTIPLY', k, .93)}).outputs[0]}, operation='MULTIPLY').outputs[0]
    g = s.n('NewGeometry').outputs['Position']
    o = s.nhieu(g, 2.4, 5, .6)
    nh = s.toan('ADD', b[0], s.doi(o, .3, .72, -.06, .12))
    return s.xong(s.bs(c, nh, 0, s.go(b[1], .35, .0006), Specular_IOR_Level=.45), '#3F3026')


@nho
def san_mach():
    s = N('san-mach')
    return s.xong(s.bs('#0C0908', .9, 0, None, Specular_IOR_Level=.1))


@nho
def tham(o=.48):
    """Thảm xám dệt sợi thô: cao độ và màu từ ảnh dệt lặp, thêm sợi rối và chỗ đi lại mòn hơn."""
    s = N('tham')
    p = s.toa('Object')
    v = s.anhxa(p, (1 / o, 1 / o, 1 / o))
    c = s.anh('tham.png', v).outputs[0]
    h = s.anh('tham-cao.png', v, 'Non-Color').outputs[0]
    n1, n2, n3 = s.nhieu(p, 1.6, 4, .6), s.nhieu(p, 420, 3, .7), s.nhieu(p, 24, 4, .6)
    c = s.tron(s.doi(n1, .35, .7, 0, .28), c, tt('#6A655C'))
    c = s.tron(s.doi(n3, .45, .75, 0, .22), c, tt('#8B857A'))
    d1, d2 = s.nhieu(s.anhxa(p, (15, 105, 1)), 1, 3, .62), s.nhieu(s.anhxa(p, (105, 15, 1), (.3, .7, 0)), 1, 3, .62)      # sợi pha đậm nhạt, nhìn từ xa vẫn ra chất dệt
    c = s.tron(s.doi(d1, .42, .68, 0, .42), c, tt('#99938A'))
    c = s.tron(s.doi(d2, .42, .68, 0, .42), c, tt('#45413B'))
    ph = s.go(n2, .45, .0012, s.go(h, 1., .0042))
    return s.xong(s.bs(c, .96, 0, ph, Sheen_Weight=.30, Sheen_Roughness=.5, Specular_IOR_Level=.15), '#6E695F')


@nho
def son_den(nham=.55, mau='#141414', san=.10):
    """Thép sơn tĩnh điện đen: hạt sần mịn, mép mòn ánh thép rất nhẹ."""
    s = N('son-den')
    o = s.toa()
    n, k = s.nhieu(o, 700, 3, .6), s.nhieu(o, 14, 4, .6)
    c = s.tron(s.doi(k, .45, .75, 0, .5), mau, '#232120')
    return s.xong(s.bs(c, s.doi(k, .3, .7, nham - .08, nham + .08), 0, s.go(n, san, .0004), Specular_IOR_Level=.45))


@nho
def son_mau(mau, nham=.5, san=.08, mon=.0):
    """Sơn mờ một màu, lấm nhẹ."""
    s = N('son-' + str(mau))
    o = s.toa()
    n, k = s.nhieu(o, 420, 3, .6), s.nhieu(o, 11, 4, .6)
    c = s.tron(s.doi(k, .40, .75, 0, .30), mau, tt(mau, 1, .62))
    if mon:
        e = s.nhieu(o, 160, 4, .7)
        c = s.tron(s.toan('MULTIPLY', s.doi(s.n('NewGeometry').outputs['Pointiness'], .52, .58), s.doi(e, .42, .6, 0, mon)), c, '#6F6A62')
    return s.xong(s.bs(c, s.doi(k, .3, .7, nham - .07, nham + .10), 0, s.go(n, san, .0004), Specular_IOR_Level=.42))


@nho
def tran():
    s = N('tran')
    g = s.n('NewGeometry').outputs['Position']
    return s.xong(s.bs(s.tron(s.nhieu(g, 3, 4), '#292725', '#33302D'), .92, 0, s.go(s.nhieu(g, 160, 3), .25, .0012), Specular_IOR_Level=.2), '#2E2B29')


@nho
def nen_toi():
    """Nỉ đen sau nan gỗ."""
    s = N('ni-den')
    g = s.n('NewGeometry').outputs['Position']
    return s.xong(s.bs('#0D0C0B', .98, 0, s.go(s.nhieu(g, 900, 2), .4, .001), Sheen_Weight=.08, Specular_IOR_Level=.1), '#0D0C0B')


# ================================================================ kim loại, nhựa
@nho
def nhom_den(nham=.40, mau='#151516'):
    """Nhôm anod đen mờ: phun cát mịn, vân tay và vệt lau chỉ hiện ở độ bóng."""
    s = N('nhom-den')
    o = s.toa()
    n = s.nhieu(o, 2200, 2, .6)
    k = s.nhieu(o, 16, 4, .62)
    v = s.nhieu(o, 60, 3, .6)
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .32, .72, -.06, .10), s.doi(v, .60, .72, 0, -.05)))
    c = s.tron(s.doi(k, .4, .75, 0, .4), mau, '#1D1D1E')
    return s.xong(s.bs(c, nh, .35, s.go(n, .10, .00025), Specular_IOR_Level=.55))


@nho
def nhom_phay(mau='#D2D2CF', nham=.35):
    """Nhôm phay: vết dao tiện đồng tâm quanh trục Z của vật, bóng loang hình quạt; phủ mờ rất mỏng vân tay."""
    s = N('nhom-phay')
    o = s.toa()
    x = s.tach(o)
    r = s.toan('SQRT', s.toan('ADD', s.toan('MULTIPLY', x[0], x[0]), s.toan('MULTIPLY', x[1], x[1])))
    v = s.nhieu(None, 1, 3, .7, 0, '1D', s.toan('MULTIPLY', r, 3400))
    v2 = s.nhieu(None, 1, 2, .6, 0, '1D', s.toan('MULTIPLY', r, 380))
    k = s.nhieu(o, 26, 3, .55)
    t = s.n('Tangent', direction_type='RADIAL', axis='Z').outputs[0]
    c = s.tron(s.doi(v2, .3, .7, 0, .22), mau, tt(mau, 1, .70))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .42, .80, 0, .07), s.doi(v2, .3, .7, -.02, .03)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .10, .0001), Anisotropic=.58, Tangent=t))


@nho
def thep_mai(mau='#B4B3AF', nham=.30, xuoc=(14, 14, 900)):
    s = N('thep-mai')
    o = s.toa()
    k = s.nhieu(o, 22, 4, .6)
    v = s.nhieu(s.anhxa(o, xuoc), 1, 3, .55)
    c = s.tron(s.doi(k, .45, .8, 0, .4), mau, tt(mau, 1, .6))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .35, .75, -.03, .14), s.doi(v, .4, .7, 0, .07)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .06, .0003)))


@nho
def dong_thau(nham=.27, cu=.26):
    """Đồng thau xỉn đều, vết tiện đồng tâm mảnh, gờ được tay cầm làm sáng."""
    s = N('dong-thau')
    o = s.toa()
    k = s.nhieu(o, 24, 5, .62)
    d = s.nhieu(o, 6, 4, .6)
    v = s.nhieu(s.anhxa(o, (14, 14, 900)), 1, 2, .5)
    c = s.tron(s.doi(k, .40, .80, 0, cu), '#B39363', '#8A6E45')
    c = s.tron(s.doi(d, .45, .75, 0, .20), c, '#94754A')
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(ge, .30, .42, .55, 0), c, '#4A3822')
    c = s.tron(s.doi(ge, .54, .62, 0, .4), c, '#CDB283')
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(k, .30, .85, -.02, .06), s.doi(v, .4, .7, 0, .04)))
    return s.xong(s.bs(c, nh, 1, s.go(v, .05, .0003)), '#7A6240')


@nho
def thiec():
    """Tôn tráng thiếc cũ: xám ấm xỉn, xước theo vòng mở nắp, lốm đốm ố ở mép."""
    s = N('thiec')
    o = s.toa()
    k, v = s.nhieu(o, 13, 5, .65), s.n('TexVoronoi', {'Vector': o, 'Scale': 75.}).outputs['Distance']
    x = s.nhieu(s.anhxa(o, (30, 700, 300), rot=(.2, .3, .7)), 1, 3, .6)
    m = s.nhieu(o, 60, 5, .7)
    c = s.tron(s.doi(v, .2, .8, 0, .45), '#ACA9A2', '#8D8A83')
    c = s.tron(s.doi(k, .45, .75, 0, .5), c, '#7D7A72')
    c = s.tron(s.doi(m, .60, .74, 0, .6), c, '#5A4A3A')
    nh = s.toan('ADD', .30, s.toan('ADD', s.doi(k, .3, .75, -.06, .18), s.doi(x, .55, .75, 0, .12)))
    return s.xong(s.bs(c, nh, .92, s.go(x, .08, .0003, s.go(k, .12, .004))))


@nho
def nhua(mau='#161617', nham=.48, san=.10, bong=.45):
    """Nhựa nhám hạt mịn, mặt phím hơi bóng vì dùng nhiều."""
    s = N('nhua-' + str(mau))
    o = s.toa()
    n, k = s.nhieu(o, 1500, 2, .6), s.nhieu(o, 40, 4, .6)
    return s.xong(s.bs(s.tron(s.doi(k, .4, .75, 0, .35), mau, tt(mau, 1, 1.5)), s.doi(k, .3, .7, nham - .07, nham + .07), 0, s.go(n, san, .0003), Specular_IOR_Level=bong))


@nho
def cao_su(mau='#121212', nham=.62):
    s = N('cao-su')
    o = s.toa()
    k = s.nhieu(o, 30, 4)
    return s.xong(s.bs(s.tron(s.doi(k, .4, .75, 0, .5), mau, '#262524'), s.doi(k, .3, .7, nham - .05, nham + .1), 0, s.go(s.nhieu(o, 500, 2), .08, .0004), Specular_IOR_Level=.35))


@nho
def mang_loa():
    """Màng loa giấy ép đen, sợi li ti."""
    s = N('mang-loa')
    o = s.toa()
    n, k = s.nhieu(o, 1100, 4, .7), s.nhieu(o, 40, 3)
    c = s.tron(s.doi(n, .4, .7), '#121211', '#2A2927')
    return s.xong(s.bs(c, s.doi(k, .3, .7, .62, .74), 0, s.go(n, .35, .0005), Specular_IOR_Level=.3))


@nho
def luoi_kim(mau='#8E8D88', o=1.9):
    """Lưới thép đan của micro: mắt lưới bằng vân cắt lỗ thật, nhìn thấy lớp mút đen bên trong."""
    s = N('luoi-kim')
    u = s.tach(s.anhxa(s.toa('UV'), (1000. / o, 1000. / o, 1)))
    a = s.toan('ABSOLUTE', s.toan('SINE', s.toan('MULTIPLY', u[0], 3.14159265)))
    b = s.toan('ABSOLUTE', s.toan('SINE', s.toan('MULTIPLY', u[1], 3.14159265)))
    day = s.toan('MINIMUM', a, b)
    f = s.doi(day, .42, .55)                                       # 0 = sợi thép, 1 = lỗ
    p = s.bs(mau, .32, 1, s.go(day, -.8, .0004))
    t = s.n('BsdfTransparent').outputs[0]
    return s.xong(s.n('MixShader', {0: f, 1: p, 2: t}).outputs[0])


@nho
def kinh_man():
    """Mặt kính màn hình tắt: đen sâu, phủ chống chói nên phản chiếu mờ và nhẹ; vài vệt lau."""
    s = N('kinh-man')
    o = s.toa()
    k = s.nhieu(o, 5, 4, .6)
    p = s.bs('#0B0B0D', s.doi(k, .3, .75, .16, .24), 0, None, Specular_IOR_Level=.45)
    e = s.n('Emission', {'Color': (1, 1, 1, 1), 'Strength': SANG_MAN}).outputs[0]
    return s.xong(s.n('AddShader', {0: p, 1: e}).outputs[0])


SANG_MAN = .25        # độ chói màn hình lúc dựng: để thấp cho hạt nhiễu hai lớp ngang nhau; ghep.py chia lại nên lớp b ứng với màn hình độ chói 1,0


@nho
def kinh_cua():
    """Kính cửa: trong, phản chiếu mỏng, bám bụi rất nhẹ."""
    s = N('kinh-cua')
    f = s.n('Fresnel', {'IOR': 1.45}).outputs[0]
    lp = s.n('LightPath')
    f = s.toan('MULTIPLY', f, s.toan('SUBTRACT', 1, s.toan('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])))
    t = s.n('BsdfTransparent', {'Color': (.93, .95, .94, 1)}).outputs[0]
    g = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': .015}).outputs[0]
    return s.xong(s.n('MixShader', {0: f, 1: t, 2: g}).outputs[0])


@nho
def phat(mau=(1, .62, .30), manh=5.):
    s = N('phat')
    e = s.n('Emission', {'Color': (*mau, 1), 'Strength': manh}).outputs[0]
    return s.xong(e)


@nho
def anh_vuon(manh=1.0):
    """Ảnh vườn ngoài cửa, phát sáng yếu. Tệp ghi (sáng / 6) mũ 1/2,2."""
    s = N('anh-vuon')
    c = s.anh('vuon.png', s.toa('UV'), 'Non-Color', 'EXTEND').outputs[0]
    q = s.n('Gamma', {'Color': c, 'Gamma': 2.2}).outputs[0]
    return s.xong(s.n('Emission', {'Color': q, 'Strength': 6. * manh}).outputs[0])


# ================================================================ giấy, vải, da
@nho
def giay(mau='#F1ECE0', day=.10, soi=.10):
    s = N('giay')
    o = s.toa()
    k = s.nhieu(o, 14, 3)
    c = s.tron(s.doi(k, .4, .75, 0, .35), mau, tt(mau, 1, .9))
    b = s.go(s.nhieu(o, 700, 3, .6), soi, .0003, s.go(s.nhieu(o, 7, 2), .10, .004))
    p = s.bs(c, .82, 0, b, Specular_IOR_Level=.25)
    t = s.n('BsdfTranslucent', {'Color': c, 'Normal': b}).outputs[0]
    return s.xong(s.n('MixShader', {0: day, 1: p, 2: t}).outputs[0])


@nho
def giay_in(tep, day=.05, nham=.78, bong=.25, toi=.84):
    """Giấy có hình in hoặc vẽ (ảnh tự sinh), theo UV."""
    s = N('in-' + tep)
    im = s.anh(tep, s.toa('UV'), lap='EXTEND').outputs[0]
    im = s.tron(1., im, (toi, toi, toi, 1), 'MULTIPLY')
    o = s.toa()
    b = s.go(s.nhieu(o, 700, 3, .6), .08, .0003, s.go(s.nhieu(o, 6, 2), .12, .005))
    p = s.bs(im, nham, 0, b, Specular_IOR_Level=bong)
    t = s.n('BsdfTranslucent', {'Color': im, 'Normal': b}).outputs[0]
    return s.xong(s.n('MixShader', {0: day, 1: p, 2: t}).outputs[0])


@nho
def mep_giay(mau='#E9E1CF', dam=.55):
    """Cạnh một tập giấy: sọc từng tờ."""
    s = N('mep-giay')
    o = s.toa()
    v = s.nhieu(s.anhxa(o, (3, 3, 2600)), 1, 3, .7)
    v2 = s.nhieu(s.anhxa(o, (5, 5, 420)), 1, 2, .6)
    c = s.tron(s.doi(v, .42, .68, 0, dam), mau, tt(mau, 1, .5))
    c = s.tron(s.doi(v2, .55, .75, 0, .45), c, tt(mau, 1, .45))
    return s.xong(s.bs(c, .85, 0, s.go(s.toan('ADD', v, v2), .5, .0006), Specular_IOR_Level=.2))


@nho
def bia_vai(mau, nham=.82):
    """Bìa sách bọc vải: thớ dệt mịn, sờn ở mép."""
    s = N('bia-vai-' + str(mau))
    o = s.toa()
    a = s.nhieu(s.anhxa(o, (1600, 60, 60)), 1, 2, .6)
    b = s.nhieu(s.anhxa(o, (60, 1600, 1600)), 1, 2, .6)
    k = s.nhieu(o, 18, 4, .6)
    h = s.toan('ADD', a, b)
    c = s.tron(s.doi(h, .7, 1.3, 0, .35), mau, tt(mau, 1, 1.35))
    c = s.tron(s.doi(k, .4, .75, 0, .35), c, tt(mau, 1, .6))
    return s.xong(s.bs(c, nham, 0, s.go(h, .22, .0004), Specular_IOR_Level=.25))


@nho
def da_thuoc(mau='#3A2418', nham=.44, hat=620., nhan=.5, sang=1.45):
    """Da thuộc: hạt da không đều nổi rõ, nếp nhăn mịn, chỗ gờ sáng màu hơn vì sờn, chỗ tì bóng hơn."""
    s = N('da-' + str(mau))
    o = s.toa()
    m = s.nhieu(o, 40, 3, .6)
    q = s.n('VectorMath', {0: o, 1: s.n('VectorMath', {0: s.n('CombineXYZ', {0: m, 1: m, 2: m}).outputs[0], 'Scale': .003}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    v = s.n('TexVoronoi', {'Vector': q, 'Scale': hat}, feature='DISTANCE_TO_EDGE').outputs[0]
    v2 = s.n('TexVoronoi', {'Vector': q, 'Scale': hat * .37}, feature='DISTANCE_TO_EDGE').outputs[0]
    n1, n2 = s.nhieu(o, 6, 4, .62), s.nhieu(o, 26, 5, .62)
    nep = s.nhieu(s.anhxa(o, (12, 30, 28)), 1.6, 5, .66, .9)
    c = s.tron(s.doi(n1, .34, .72, 0, .55), mau, tt(mau, 1, .50))
    c = s.tron(s.doi(n2, .50, .78, 0, .35), c, tt(mau, 1, sang))
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(ge, .515, .56, 0, .55), c, tt(mau, 1, 2.4))
    c = s.tron(s.doi(v, 0, .12, .55, 0), c, tt(mau, 1, .30))
    c = s.tron(s.toan('MULTIPLY', s.doi(nep, .56, .66), .30 * nhan), c, tt(mau, 1, 1.9))
    h = s.toan('ADD', s.toan('MULTIPLY', s.doi(v, 0, .22), .7), s.toan('MULTIPLY', s.doi(v2, 0, .12), .45))
    ph = s.go(h, .75, .0006, s.go(s.doi(nep, .38, .62), .22 * nhan, .005))
    nh = s.toan('ADD', nham, s.toan('ADD', s.doi(n1, .3, .75, -.08, .12), s.doi(v, 0, .12, .14, 0)))
    return s.xong(s.bs(c, nh, 0, ph, Specular_IOR_Level=.42), mau)


@nho
def chi_may(mau='#B08F62'):
    s = N('chi')
    return s.xong(s.bs(mau, .7, 0, s.go(s.nhieu(s.toa(), 2600, 2), .3, .0003), Sheen_Weight=.2))


@nho
def vai(mau, nham=.92, soi=900):
    s = N('vai-' + str(mau))
    o = s.toa()
    k, n = s.nhieu(o, 40, 3), s.nhieu(o, soi, 2, .7)
    c = s.tron(s.doi(k, .35, .75, 0, .4), mau, tt(mau, 1, .7))
    return s.xong(s.bs(c, nham, 0, s.go(n, .35, .0006), Sheen_Weight=.25, Specular_IOR_Level=.2))


# ================================================================ gốm, cây
@nho
def su_men(mau='#0B2620', nham=.13):
    """Sứ men xanh rêu sẫm: men dày mỏng, mép miệng lộ cốt nâu, đốm sắt li ti."""
    s = N('su-men')
    o = s.toa()
    k, h = s.nhieu(o, 22, 4, .6), s.nhieu(o, 420, 2, .5)
    c = s.tron(s.doi(k, .32, .72), tt(mau, 1, .80), '#10342C')
    c = s.tron(s.doi(h, .70, .76, 0, .5), c, '#2C241B')
    ge = s.n('NewGeometry').outputs['Pointiness']
    c = s.tron(s.doi(ge, .56, .66, 0, .75), c, '#6B5138')
    ph = s.go(s.nhieu(o, 30, 3), .07, .0025, s.go(h, .03, .0004))
    return s.xong(s.bs(c, s.doi(k, .3, .75, nham, nham + .10), 0, ph, Specular_IOR_Level=.5, Coat_Weight=.35, Coat_Roughness=.06))


@nho
def gom_tho(mau='#8C7B66', nham=.8):
    s = N('gom-tho')
    o = s.toa()
    k, h = s.nhieu(o, 9, 5, .65), s.nhieu(o, 300, 3, .6)
    c = s.tron(s.doi(k, .35, .75, 0, .6), mau, tt(mau, 1, .62))
    c = s.tron(s.doi(h, .60, .72, 0, .4), c, tt(mau, 1, 1.4))
    return s.xong(s.bs(c, s.doi(k, .3, .7, nham - .08, nham + .1), 0, s.go(h, .3, .0008, s.go(k, .25, .003)), Specular_IOR_Level=.3))


@nho
def ca_phe():
    s = N('ca-phe')
    return s.xong(s.bs('#1A0C06', .04, 0, None, Specular_IOR_Level=.5))


@nho
def dat_trong():
    s = N('dat')
    o = s.toa()
    n = s.nhieu(o, 160, 5, .7)
    return s.xong(s.bs(s.doc(n, [(.3, '#1C140E'), (.6, '#3A2A1D'), (.8, '#6A5743')]), .95, 0, s.go(n, 1, .004)))


@nho
def la_cay(m1='#23401F', m2='#4C6E35', trong=.22):
    """Lá trầu bà: bóng nhẹ, gân giữa sáng, gân bên cong, mỗi lá một sắc, vài lá ngả vàng."""
    s = N('la')
    x = s.tach(s.toa('UV'))
    u, g = x[0], s.toan('ABSOLUTE', s.toan('SUBTRACT', x[1], .5))
    r = s.tach(s.thuoc('la'))
    o = s.toa()
    k = s.nhieu(o, 60, 4, .6)
    f = s.toan('FRACT', s.toan('ADD', s.toan('SUBTRACT', s.toan('MULTIPLY', u, 7), s.toan('MULTIPLY', s.toan('POWER', g, .8), 6.0)), s.toan('MULTIPLY', k, .35)))
    gan = s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', f, .5)), .42, .5, 0, 1, True)
    c = s.tron(s.doi(k, .28, .76), m1, m2)
    c = s.tron(s.toan('MULTIPLY', gan, .28), c, '#7F9C5C')
    c = s.tron(s.doi(g, .008, .035, .80, 0), c, '#9DB47A')
    c = s.tron(s.toan('MULTIPLY', r[0], .45), c, '#6E8C45')
    c = s.tron(s.doi(r[1], .90, 1, 0, .6), c, '#A79A4C')
    c = s.tron(s.toan('MULTIPLY', s.n('NewGeometry').outputs['Backfacing'], .4), c, '#8FA874')
    ph = s.go(s.toan('ADD', s.toan('MULTIPLY', gan, -.55), s.doi(g, 0, .05, -1, 0)), .45, .0010, s.go(k, .18, .0020))
    p = s.bs(c, s.doi(k, .3, .7, .28, .42), 0, ph, Specular_IOR_Level=.5, Coat_Weight=.12, Coat_Roughness=.22)
    t = s.n('BsdfTranslucent', {'Color': s.tron(.55, c, '#9CBB4E'), 'Normal': ph}).outputs[0]
    return s.xong(s.n('MixShader', {0: trong, 1: p, 2: t}).outputs[0], '#3E5C30')


@nho
def go_but(mau1='#D3AE80', mau2='#B08452'):
    s = N('go-but')
    v = s.nhieu(s.anhxa(s.toa(), (4, 300, 300)), 1, 4, .65)
    return s.xong(s.bs(s.tron(s.doi(v, .32, .72), mau1, mau2), .6, 0, s.go(v, .15, .0003)))


@nho
def phim_chu():
    """Mặt phím nhựa mờ, chữ xám nhạt từ ảnh, chỗ gõ nhiều bóng hơn."""
    s = N('phim-chu')
    o = s.toa()
    im = s.anh('chu-phim.png', s.toa('UV'), 'Non-Color', 'EXTEND').outputs[0]
    k, n = s.nhieu(o, 60, 3), s.nhieu(o, 1500, 2, .6)
    c = s.tron(s.doi(k, .4, .75, 0, .4), '#1A1A19', '#262523')
    c = s.tron(im, c, '#A9A69C')
    return s.xong(s.bs(c, s.doi(k, .3, .7, .38, .54), 0, s.go(n, .10, .0003), Specular_IOR_Level=.42))


@nho
def kinh_den():
    s = N('kinh-den')
    return s.xong(s.bs('#050506', .07, 0, None, Specular_IOR_Level=.5))


@nho
def vai_mong():
    """Vải lưới lọc hơi: mỏng, nhìn xuyên được."""
    s = N('vai-mong')
    p = s.bs('#0C0C0C', .9, 0, None, Sheen_Weight=.3)
    t = s.n('BsdfTransparent').outputs[0]
    f = s.doi(s.n('LayerWeight', {'Blend': .5}).outputs['Facing'], 0, 1, .42, .06)
    return s.xong(s.n('MixShader', {0: f, 1: p, 2: t}).outputs[0])


@nho
def soc_cheo():
    """Thanh gỗ bảng lắp sơn sọc chéo đen ngà, chỉ sờn ở cạnh."""
    s = N('soc-cheo')
    o = s.toa()
    x = s.tach(o)
    f = s.toan('FRACT', s.toan('ADD', s.toan('MULTIPLY', x[0], 17.2), s.toan('MULTIPLY', x[1], 17.2)))
    k, m = s.nhieu(o, 90, 4, .65), s.nhieu(o, 420, 3, .6)
    c = s.tron(s.doi(f, .488, .512), '#DDD4BF', '#171615')
    c = s.tron(s.doi(k, .45, .8, 0, .20), c, '#8F8472')
    c = s.tron(s.doi(m, .70, .78, 0, .5), c, '#7C6446')
    c = s.tron(s.toan('MULTIPLY', s.doi(s.n('NewGeometry').outputs['Pointiness'], .56, .66), s.doi(k, .45, .6)), c, '#7A5C3C')
    return s.xong(s.bs(c, s.doi(k, .3, .7, .42, .56), 0, s.go(k, .05, .0006), Specular_IOR_Level=.4))