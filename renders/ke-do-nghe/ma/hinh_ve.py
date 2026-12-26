# -*- coding: utf-8 -*-
"""Tự sinh mọi ảnh dán trong cảnh: vữa trét tay, sàn xương cá, bản phân cảnh bút chì, trang kịch bản, dải lịch quay, mẫu màu.
Chạy: python hinh_ve.py <thư-mục-ra> [tên ...]   (cần numpy, pillow, scipy)"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

KHO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RA = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else os.environ.get('TEX', '/tmp/tex')
MAU = dict(reu=(18, 58, 50), cam=(198, 87, 43), xam=(170, 183, 154), do=(178, 63, 53), dem=(14, 35, 56), giay=(244, 241, 234))


def tim(p):
    for q in (p, p.replace('public/home/', 'public/')):
        if os.path.exists(os.path.join(KHO, q)):
            return os.path.join(KHO, q)
    raise FileNotFoundError(p)


def luu(a, ten):
    im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    im.save(os.path.join(RA, ten + '.tam.png'))
    os.replace(os.path.join(RA, ten + '.tam.png'), os.path.join(RA, ten))
    print(ten, im.size, flush=True)


def nhieu(h, w, buoc, rs, lap=False):
    """Nhiễu mượt: buoc = cỡ hạt (điểm ảnh), có thể là (dọc, ngang)."""
    by, bx = buoc if isinstance(buoc, tuple) else (buoc, buoc)
    gy, gx = max(2, int(round(h / by))), max(2, int(round(w / bx)))
    g = rs.rand(gy, gx).astype(np.float32)
    g = np.pad(g, 2, mode='wrap' if lap else 'reflect')
    y = (np.arange(h) + .5) / h * gy + 1.5
    x = (np.arange(w) + .5) / w * gx + 1.5
    a = nd.map_coordinates(g, np.meshgrid(y, x, indexing='ij'), order=3, mode='nearest') if h * w < 3e6 else \
        np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC, box=(2, 2, gx + 2, gy + 2)))
    return a


# ---------------------------------------------------------------- vữa
def vua():
    """Cao độ vữa vôi: hơn nghìn nhát bay chồng nhau, mỗi nhát hơi nghiêng, để gờ mỏng ở mép.
    Phủ trọn mặt tường 19 m x 3,4 m, 2 mm mỗi điểm, nên không chỗ nào lặp lại."""
    rs = np.random.RandomState(4)
    W, H = 9728, 1740
    m = 512.  # điểm / mét
    a = .5 + .16 * (nhieu(H, W, 300, rs, True) - .5) + .10 * (nhieu(H, W, 90, rs, True) - .5)
    for i in range(1060):
        L, B = rs.uniform(.35, 1.05) * m, rs.uniform(.14, .27) * m
        cx, cy = rs.uniform(0, W), rs.uniform(0, H)
        g = math.radians(rs.choice([rs.normal(28, 20), rs.normal(-32, 22), rs.normal(85, 18)]))
        cong = rs.uniform(-.35, .35) / L
        R = int(math.hypot(L, B) / 2 + 12)
        ys, xs = np.mgrid[-R:R, -R:R].astype(np.float32)
        u = xs * math.cos(g) + ys * math.sin(g)
        v = -xs * math.sin(g) + ys * math.cos(g) + cong * u * u
        n = nhieu(2 * R, 2 * R, 34, rs) - .5
        du = np.clip((L / 2 - np.abs(u) + n * 60) / 34, 0, 1)
        dv = np.clip((B / 2 - np.abs(v) + n * 26) / 20, 0, 1)
        mk = du * dv
        mk = mk * mk * (3 - 2 * mk)
        ngh = rs.uniform(-.10, .10) * v / B + rs.uniform(-.05, .05) * u / L
        go = np.exp(-((np.abs(v) - B / 2 + 8) / 9.) ** 2) * du * (rs.uniform(.0, .030) if rs.rand() < .35 else 0)
        keo = np.interp(v + 6 * n, np.linspace(-R, R, R), nd.gaussian_filter1d(rs.randn(R), 1.1))      # vệt kéo mảnh dọc theo nhát bay
        yy, xx = (np.arange(-R, R) + int(cy)) % H, (np.arange(-R, R) + int(cx)) % W
        q = a[np.ix_(yy, xx)]
        moi = .55 * nd.uniform_filter(q, 41) + .45 * (.5 + rs.uniform(-.09, .09)) + ngh + rs.uniform(.0015, .0065) * keo
        a[np.ix_(yy, xx)] = q * (1 - mk * .82) + moi * mk * .82 + go
    soc = nhieu(H, W, (3, 60), rs, True) - .5
    a = a + .002 * soc + .012 * (nhieu(H, W, 9, rs, True) - .5)
    a = nd.gaussian_filter(a, .8, mode='wrap')
    lo, hi = np.percentile(a, .3), np.percentile(a, 99.7)
    a = np.clip((a - lo) / (hi - lo), 0, 1)
    Image.fromarray((a * 65535).astype(np.uint16)).save(os.path.join(RA, 'vua-tuong.tam.png'))
    os.replace(os.path.join(RA, 'vua-tuong.tam.png'), os.path.join(RA, 'vua-tuong.png'))
    print('vua-tuong.png', a.shape, flush=True)


# ---------------------------------------------------------------- sàn
def san():
    """Sàn sồi xương cá, ô lặp 1,44 m."""
    rs = np.random.RandomState(9)
    N = 2048
    q = N / 12.          # bề rộng thanh 0,12 m; dài 0,72 m (6 lần)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / q
    s = (x + y) / math.sqrt(2) * math.sqrt(2)       # giữ ô lặp: xương cá theo lưới vuông
    X, Y = x, y
    b = 6
    # xương cá lưới vuông: ô (i,j) thuộc thanh ngang hay dọc
    i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
    k = (i - j) % (2 * b)
    ngang = k < b
    dau = np.where(ngang, i - k, j - (2 * b - 1 - k))
    hang = np.where(ngang, j, i)
    ma = (np.where(ngang, 1, 2) * 7919 + (dau % 12) * 104729 + (hang % 12) * 1299709) % 9973
    r1 = rs.rand(9973)[ma]
    r2 = rs.rand(9973)[ma]
    doc = np.where(ngang, X, Y)
    ng = np.where(ngang, Y - np.floor(Y), X - np.floor(X))
    dl = np.where(ngang, X - dau, Y - dau)
    van = np.zeros((N, N), np.float32)
    n1 = nhieu(N, N, (5, 190), rs, True)
    n2 = nhieu(N, N, (190, 5), rs, True)
    f1 = nhieu(N, N, (2.2, 60), rs, True)
    f2 = nhieu(N, N, (60, 2.2), rs, True)
    van = np.where(ngang, .65 * n1 + .35 * f1, .65 * n2 + .35 * f2)
    c1, c2 = np.array([.70, .53, .36]), np.array([.47, .33, .21])
    t = np.clip(.25 + .75 * (van - .2) * 1.2 + (r1 - .5) * .5, 0, 1)[..., None]
    c = c1 * (1 - t) + c2 * t
    c = c * (1 + (r2 - .5) * .14)[..., None]
    kh = np.minimum(np.minimum(ng, 1 - ng), np.minimum(dl, b - dl)) * 120  # mm tới mép
    ke = np.clip(kh / 1.2, 0, 1)
    c = c * (.28 + .72 * ke)[..., None]
    luu(c, 'san-mau.png')
    luu(np.clip(.75 * np.clip(kh / 1.6, 0, 1) + .25 * (1 - van), 0, 1), 'san-cao.png')


# ---------------------------------------------------------------- bút chì
def net_chi(anh, ho=None, W=1400, rs=None, dam=1.0, cat=None):
    """Biến ảnh công ty thành tranh phân cảnh bút chì: viền theo mép và chiều sâu, đánh bóng bằng nét gạch chéo."""
    rs = rs or np.random.RandomState(1)
    im = Image.open(tim(anh)).convert('RGB')
    if cat:
        w, h = im.size
        im = im.crop((int(cat[0] * w), int(cat[1] * h), int(cat[2] * w), int(cat[3] * h)))
    H = round(im.height * W / im.width)
    g = np.asarray(im.resize((W, H), Image.LANCZOS).convert('L')).astype(np.float32) / 255
    rung = (nhieu(H, W, 26, rs) - .5) * 5
    rung2 = (nhieu(H, W, 26, rs) - .5) * 5
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    def lay(a):
        return nd.map_coordinates(a, [yy + rung, xx + rung2], order=1, mode='nearest')
    m = nd.median_filter(np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W // 2, H // 2))), 7).astype(np.float32) / 255
    m = np.asarray(Image.fromarray(m).resize((W, H), Image.BICUBIC))
    s = 2.4
    d = nd.gaussian_filter(m, s) - .985 * nd.gaussian_filter(m, s * 1.6)
    vien = 1 - np.clip(1 + np.tanh(70 * (d - .0005)), 0, 1)
    vien = nd.gaussian_filter(np.clip(vien, 0, 1), .9)
    if ho is not None:
        p = os.path.join(KHO, 'renders/chieu-sau/anh', ho + '.webp')
        z = Image.open(p).convert('L')
        if cat:
            w, h = z.size
            z = z.crop((int(cat[0] * w), int(cat[1] * h), int(cat[2] * w), int(cat[3] * h)))
        z = np.asarray(z.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        e = nd.maximum_filter(z, 5) - nd.minimum_filter(z, 5)
        vien = np.maximum(vien, nd.gaussian_filter(np.clip((e - .035) / .06, 0, 1), 1.1) * 1.0)
    vien = lay(vien)
    t = nd.gaussian_filter(m, 9)
    lo, hi = np.percentile(t, 4), np.percentile(t, 92)
    t = np.clip((t - lo) / (hi - lo), 0, 1)
    toi = np.zeros((H, W), np.float32)
    for (goc, p, ng, kk) in ((52, 8.5, .62, .42), (47, 7.0, .40, .5), (-38, 7.5, .22, .5)):
        a = math.radians(goc)
        f = (xx * math.cos(a) + yy * math.sin(a)) / p + 1.2 * nhieu(H, W, 60, rs)
        soi = np.clip(1.15 * np.cos(2 * math.pi * f) - .25, 0, 1)
        soi *= .45 + .75 * nhieu(H, W, 16, rs)
        toi = np.maximum(toi, soi * np.clip((ng - t) / .18, 0, 1) * kk)
    toi = toi + .18 * np.clip(.35 - t, 0, 1)
    hat = .72 + .5 * nhieu(H, W, 2.2, rs) - .12 * nhieu(H, W, 5, rs)
    chi = np.clip((np.clip(vien, 0, 1) * .95 + toi) * hat * dam, 0, .93)
    return chi


def giay_nen(h, w, rs, mau=(.955, .938, .895)):
    a = 1 + .018 * (nhieu(h, w, 60, rs) - .5) + .03 * (nhieu(h, w, 2.5, rs) - .5) - .02 * (nhieu(h, w, 300, rs))
    return np.clip(a[..., None] * np.array(mau), 0, 1)


def net_tay(d, p, q, rs, w=3, m=(70, 66, 62), lan=2, rung=2.0):
    """Nét thước kẻ tay: hai lượt chồng, hơi lố đầu."""
    for _ in range(lan):
        n = 14
        t = np.linspace(-.006, 1.006, n)
        o = np.cumsum(rs.normal(0, rung * .35, n))
        o -= np.linspace(o[0], o[-1], n)
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) + 1e-6
        P = [(p[0] + dx * a - dy / L * b + rs.normal(0, .3), p[1] + dy * a + dx / L * b) for a, b in zip(t, o + rs.normal(0, .8))]
        d.line(P, fill=m, width=w)


def chu_mo(d, x, y, w, rs, cao=9, m=(120, 114, 106), tu=None):
    """Dòng chữ giả: vệt ngắn nối nhau, không đọc được."""
    c = x
    while c < x + w:
        l = rs.uniform(1.6, 6.5) * cao
        l = min(l, x + w - c)
        if l > cao * .7:
            n = max(3, int(l / (cao * .32)))
            P = [(c + l * i / n, y + rs.uniform(-.42, .42) * cao) for i in range(n + 1)]
            d.line(P, fill=m, width=max(1, int(cao * .19)))
        c += l + cao * rs.uniform(.6, 1.0)


def chu_in(d, x, y, w, rs, cao=8, m=(120, 114, 106)):
    """Dòng chữ in cỡ nhỏ: từng từ là một vạch ngắn đều nét, không đọc được."""
    c = x
    while c < x + w - cao:
        l = min(rs.uniform(1.4, 4.2) * cao, x + w - c)
        d.rectangle((c, y, c + l, y + cao * .62), fill=m)
        c += l + cao * .8


def _cung(cx, cy, rx, ry, a0, a1, n=9):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


NET_MAY = [  # nét rời để ghép ngẫu nhiên thành ô chữ: phần tròn, rồi phần thẳng
    [_cung(.46, .5, .44, .5, 0, 360, 13), _cung(.5, .5, .46, .5, 48, 312), _cung(.42, .5, .46, .5, 228, -48), [(0, 0)] + _cung(.46, .55, .46, .45, 180, 0) + [(.92, 0)],
     [(0, 1)] + _cung(.46, .45, .46, .45, 180, 360) + [(.92, 1)], _cung(.46, .74, .36, .26, 20, 250, 7) + _cung(.46, .26, .36, .26, 70, -160, 7), [(0, 0)] + _cung(.5, .6, .5, .4, 180, 40, 6)],
    [[(.02, 0), (.02, 1)], [(.9, 0), (.9, 1)], [(.06, .52), (.86, .52)], [(.46, 0), (.46, 1)], [(.1, 0), (.8, 0)], [(.05, 1), (.85, 1)]]]


def chu_may(d, x, y, w, rs, cao, m=(52, 49, 46), hoa=False, dam=1.0, so=0):
    """Dòng chữ đánh máy nhìn từ xa: mỗi ô đều nhau có vài nét ghép ngẫu nhiên, đọc không ra chữ gì.
    x, y: góc trái, chân dòng; cao: cao chữ thường (điểm ảnh); mỗi ô rộng 1,4 lần cao chữ thường.
    so: đúng chừng ấy ô liền nhau, nằm giữa bề rộng w."""
    o = 1.40 * cao
    c = x + (w - so * o + .28 * o) / 2 if so else x
    be = max(1, int(round(cao * .15 * dam)))
    while c < x + w:
        n = so or int(rs.choice([1, 2, 3, 4, 5, 6, 7, 8], p=[.05, .16, .22, .20, .15, .11, .07, .04]))
        for _ in range(n):
            if c + o > x + w:
                return
            h = cao * (1.32 if hoa else 1.0)
            tron, thang = NET_MAY
            for q in [tron[rs.randint(len(tron))]] * (rs.rand() < .8) + [thang[j] for j in rs.choice(len(thang), 1 + (rs.rand() < .25), replace=False)]:
                d.line([(c + u * o * .72, y - v * h) for u, v in q], fill=m, width=be)
            r = rs.rand()
            if not hoa and r < .26:                                 # nét vươn lên hoặc thòng xuống
                t = c + (.0 if r < .13 else .66) * o
                d.line([(t, y), (t, y - 1.5 * cao)] if r < .19 else [(t, y - cao), (t, y + .45 * cao)], fill=m, width=be)
            c += o
        if so:
            return
        c += o


CANH = [  # (ảnh, tên chiều sâu, vùng cắt)
    ('public/home/careers-shoot.webp', 'careers-shoot', None),
    ('public/home/team-briefing.jpg', 'team-briefing', None),
    ('public/home/careers-shoot.webp', 'careers-shoot', (.52, .02, 1, .50)),
    ('public/hy-garden/front-yard.jpg', 'front-yard', (0, .18, 1, .93)),
    ('public/home/team-briefing.jpg', 'team-briefing', (.55, .02, 1, .47)),
    ('public/hy-garden/upstairs-workspace.jpg', 'upstairs-workspace', (0, .10, 1, .85)),
    ('public/home/careers-hero-creator.jpg', 'careers-hero-creator', (0, .06, 1, .51)),
    ('public/images/MIDDLE YARD.jpeg', 'middle-yard', (0, .22, 1, .97)),
    ('public/home/careers-team-moment.webp', 'careers-team-moment', (0, .40, 1, .775)),
    ('public/home/team-briefing.jpg', 'team-briefing', (.10, .22, .60, .72)),
]


def ban_phan_canh():
    """Ba tờ A3 ngang (420x297 mm) và hai tờ A4: khung phim bút chì, mũi tên máy, dòng ghi chú."""
    rs = np.random.RandomState(21)
    kho = {}
    def khung(i, W):
        k = (i, W)
        if k not in kho:
            a, h, c = CANH[i]
            kho[k] = net_chi(a, h, W, np.random.RandomState(50 + i), .95, c)
        return kho[k]
    def to(ten, w, h, bo, R):
        """bo: danh sách (i, x, y, rộng) theo mm; tỉ lệ khung 16:9; R điểm/mm."""
        W, H = int(w * R), int(h * R)
        a = giay_nen(H, W, rs)
        im = Image.fromarray((a * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for i, x, y, r in bo:
            X, Y, L = int(x * R), int(y * R), int(r * R)
            K = int(L * 9 / 16)
            c = khung(i, 1400)
            c = np.asarray(Image.fromarray(c).resize((L, int(c.shape[0] * L / c.shape[1])), Image.LANCZOS))
            s = max(0, (c.shape[0] - K) // 2)
            c = c[s:s + K]
            b = np.asarray(im).astype(np.float32) / 255
            v = b[Y:Y + c.shape[0], X:X + L]
            v[...] = v * (1 - c[..., None] * np.array([.86, .87, .88]))
            im = Image.fromarray((b * 255).astype(np.uint8))
            d = ImageDraw.Draw(im)
            w0 = max(2, int(.62 * R))
            for p, q in (((X, Y), (X + L, Y)), ((X + L, Y), (X + L, Y + K)), ((X + L, Y + K), (X, Y + K)), ((X, Y + K), (X, Y))):
                net_tay(d, p, q, rs, w0, (58, 55, 52))
            for j in range(3 if r > 100 else 2):
                chu_mo(d, X, Y + K + (5 + j * 5.2) * R * (1 if r > 100 else .8), L * rs.uniform(.55, .95), rs, 2.3 * R * (1 if r > 100 else .8), (112, 106, 98))
        # mũi tên hướng máy bằng chì màu cam đất
        for i, x, y, r in bo[:2]:
            K = r * 9 / 16
            x0, y0 = (x + r * .30) * R, (y + K * .84) * R
            x1, y1 = (x + r * .62) * R, (y + K * .80) * R
            net_tay(d, (x0, y0), (x1, y1), rs, max(2, int(.9 * R)), (190, 92, 52), 2, 3)
            for s in (-1, 1):
                net_tay(d, (x1, y1), (x1 - 5.5 * R, y1 + s * 3.6 * R), rs, max(2, int(.9 * R)), (190, 92, 52), 1, 1)
        luu(im.filter(ImageFilter.GaussianBlur(.5)), ten)
    R = 4.2
    to('bang-1.png', 420, 297, [(0, 26, 24, 368)], R)
    to('bang-2.png', 420, 297, [(1, 24, 22, 178), (3, 218, 22, 178), (4, 24, 158, 178), (8, 218, 158, 178)], R)
    to('bang-3.png', 420, 297, [(6, 22, 20, 118), (2, 151, 20, 118), (7, 280, 20, 118), (5, 22, 112, 118), (9, 151, 112, 118), (0, 280, 112, 118), (3, 22, 204, 118), (8, 151, 204, 118), (4, 280, 204, 118)], R)
    to('bang-4.png', 297, 210, [(2, 18, 16, 126), (6, 153, 16, 126), (9, 18, 112, 126), (7, 153, 112, 126)], 4.6)
    to('bang-5.png', 297, 210, [(5, 22, 18, 252)], 4.6)


# ---------------------------------------------------------------- kịch bản
def kich_ban():
    """Trang kịch bản: dòng mờ đúng nhịp kịch bản phim (đề cảnh, hành động, tên nhân vật, thoại), không đọc được."""
    rs = np.random.RandomState(33)
    def trang(ten, mau, bia=False):
        R = 6
        W, H = 210 * R, 297 * R
        im = Image.fromarray((giay_nen(H, W, rs, mau) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        c = 1.8 * R                                                 # chữ đánh máy cỡ 12: thường cao 1,8 mm, dòng cách 4,23 mm
        def dong(x, y, w, **k):
            chu_may(d, x * R, y * R, w * R, rs, k.pop('cao', 1.8) * R, **k)
        if bia:
            dong(105 - 32, 112, 64, cao=2.15, hoa=True, dam=1.5)
            d.line([(73 * R, 114.4 * R), (137 * R, 114.4 * R)], fill=(64, 60, 57), width=int(.5 * R))
            for y, w in ((133, 26), (143, 44), (232, 50), (236.3, 38)):
                dong(105 - w / 2, y, w)
        else:
            y = 28
            dong(178, 18, 8)
            while y < 268:
                k = rs.choice(4, p=[.16, .34, .20, .30])
                if k == 0:
                    dong(38, y, rs.uniform(48, 92), hoa=True, dam=1.25); y += 8.46
                elif k == 1:
                    n = rs.randint(2, 6)
                    for i in range(n):
                        dong(38, y, rs.uniform(132, 150) if i < n - 1 else rs.uniform(30, 120)); y += 4.23
                    y += 4.23
                else:
                    dong(94, y, rs.uniform(16, 34), hoa=True); y += 4.23
                    n = rs.randint(1, 5)
                    for i in range(n):
                        dong(64, y, rs.uniform(72, 88) if i < n - 1 else rs.uniform(18, 74)); y += 4.23
                    y += 4.23
        luu(im.filter(ImageFilter.GaussianBlur(.6)), ten)
    trang('kb-bia.png', (.955, .94, .90), True)
    trang('kb-trang.png', (.955, .94, .90))
    trang('kb-hong.png', (.90, .74, .72))
    trang('kb-xanh.png', (.71, .79, .84))
    trang('kb-vang.png', (.94, .88, .66))


# ---------------------------------------------------------------- bảng lịch quay
def lich_quay():
    """Từng dải nam châm: nền màu trầm, ô số cảnh, các vạch chữ mờ. Một ảnh gồm 32 dải đứng, dải thứ i trên bảng lấy cột i
    nên không dải nào trùng nội dung; hai cột cuối cho hai dải rời trên kệ."""
    rs = np.random.RandomState(8)
    n, w, h = 32, 88, 1900
    im = Image.new('RGB', (n * w, h))
    d = ImageDraw.Draw(im)
    bang = [(226, 219, 202), (150, 160, 136), (164, 104, 74), (38, 66, 60), (190, 162, 108), (138, 66, 58), (84, 102, 118), (226, 219, 202), (72, 92, 78), (184, 166, 146)]
    for i in range(n):
        k = {30: 4, 31: 9}.get(i, (i * 5 + 3) % 24)
        c = np.array(bang[(k * 7 + k // 5) % len(bang)]) * rs.uniform(.93, 1.03)
        c = c if c.min() > 180 else ha(c, .72)
        x = i * w
        d.rectangle((x, 0, x + w, h), fill=tuple(int(min(255, v)) for v in c))
        toi = c @ (.30, .59, .11) < 112
        m = tuple(int(v + (238 - v) * .74) if toi else int(v * .34) for v in c)
        ke = tuple(int(v + (225 - v) * .45) if toi else int(v * .60) for v in c)
        # số cảnh trong khung, ngày đêm, số trang; giữa là số vai theo hàng của cột đầu bảng; dưới là bối cảnh viết dọc
        d.rectangle((x + 12, 26, x + w - 12, 104), outline=ke, width=3)
        chu_may(d, x, 74, w, rs, 13, m, True, 1.3, so=rs.randint(1, 4))
        chu_may(d, x, 142, w, rs, 10, m, True, so=rs.randint(2, 5))
        for j in range(1, 13):
            y = 60 + j * 92
            if j > 1 and rs.rand() < .34:
                chu_may(d, x, y + 34, w, rs, 11.5, m, True, 1.15, so=rs.randint(1, 3))
            if j in (1, 12):
                d.line([(x + 5, y + 60), (x + w - 5, y + 60)], fill=ke, width=2)
        doc = Image.new('RGB', (h - 1276 - 56, w - 12), tuple(int(min(255, v)) for v in c))
        dd = ImageDraw.Draw(doc)
        chu_may(dd, 6, 34, doc.width * rs.uniform(.50, .92), rs, 11.5, m, True, 1.3)
        chu_may(dd, 6, 62, doc.width * rs.uniform(.55, .98), rs, 10.5, m)
        im.paste(doc.rotate(90, expand=True), (x + 6, 1262))
    a = np.asarray(im).astype(np.float32) / 255
    a *= (1 + .05 * (nhieu(h, n * w, 40, rs) - .5) + .05 * (nhieu(h, n * w, 3, rs) - .5))[..., None]
    luu(a, 'lich-dai.png')
    # cột tiêu đề bên trái bảng
    W, H = 420, 1900
    im = Image.fromarray((giay_nen(H, W, rs, (.93, .905, .85)) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for j in range(20):
        y = 60 + j * 92
        d.line([(14, y + 60), (W - 14, y + 60)], fill=(168, 158, 142), width=3)
        chu_may(d, 26, y + 36, 32, rs, 12, (84, 79, 72), True)
        chu_may(d, 84, y + 36, rs.uniform(130, 300), rs, 12.5, (70, 66, 60), rs.rand() < .8, 1.1)
    luu(im, 'lich-dau.png')


# ---------------------------------------------------------------- mẫu màu
def ha(m, k):
    """Hạ độ sáng tuyến tính k lần để trong nắng nhìn ra đúng mã màu công ty."""
    v = np.asarray(m, float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) * k
    return np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055) * 255


def mau_mau():
    """Thẻ mẫu màu: mảng màu công ty, chân thẻ trắng ngà có vài vạch chữ mờ. Mỗi màu ba sắc độ."""
    rs = np.random.RandomState(5)
    for k, c in MAU.items():
        W, H = 360, 1500
        a = giay_nen(H, W, rs, (.955, .945, .92))
        im = Image.fromarray((a * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        c = np.array(c, float)
        for j, f in enumerate((1., .72, .45)):
            y0, y1 = 24 + j * 372, 24 + j * 372 + 352
            m = c * f + np.array([246, 243, 236]) * (1 - f)
            m = ha(m, 1 - .38 * f)
            if k == 'giay':
                m = np.array([[244, 241, 234], [236, 230, 218], [226, 217, 200]][j], float)
            d.rectangle((24, y0, W - 24, y1), fill=tuple(int(v) for v in m))
        chu_in(d, 30, 1152, 130, rs, 13, (112, 107, 100))
        chu_in(d, 30, 1176, 84, rs, 10, (150, 144, 136))
        a = np.asarray(im).astype(np.float32) / 255
        a *= (1 + .025 * (nhieu(H, W, 2.6, rs) - .5) + .02 * (nhieu(H, W, 120, rs) - .5))[..., None]
        luu(a, f'mau-{k}.png')
        # thẻ đặc một màu
        b = giay_nen(H, W, rs, (.955, .945, .92))
        im = Image.fromarray((b * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 1330), fill=tuple(int(v) for v in (c if k == 'giay' else ha(c, .62))))
        chu_in(d, 26, 1352, 96, rs, 11, (124, 119, 111))         # nằm trên chốt đồng, không bị chốt đè
        chu_in(d, 26, 1372, 62, rs, 9, (156, 150, 142))
        b = np.asarray(im).astype(np.float32) / 255
        b *= (1 + .03 * (nhieu(H, W, 2.6, rs) - .5) + .03 * (nhieu(H, W, 120, rs) - .5))[..., None]
        luu(b, f'dac-{k}.png')


def dong_ho():
    """Mặt đồng hồ bấm giờ 0..60, chữ số tối giản."""
    from PIL import ImageFont
    N = 1024
    im = Image.new('RGB', (N, N), (240, 235, 222))
    d = ImageDraw.Draw(im)
    c = N / 2
    for i in range(300):
        a = 2 * math.pi * i / 300 - math.pi / 2
        r1 = 470
        l = 58 if i % 25 == 0 else 38 if i % 5 == 0 else 16
        w = 10 if i % 25 == 0 else 5 if i % 5 == 0 else 2
        d.line([(c + math.cos(a) * r1, c + math.sin(a) * r1), (c + math.cos(a) * (r1 - l), c + math.sin(a) * (r1 - l))], fill=(34, 32, 30), width=w)
    f = None
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):
            f = ImageFont.truetype(p, 84)
            break
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        t = str(60 if i == 0 else i * 5)
        d.text((c + math.cos(a) * 352, c + math.sin(a) * 352), t, fill=(40, 38, 35), font=f, anchor='mm')
    d.ellipse((c - 120, c - 40, c + 120, c + 200), outline=(90, 86, 80), width=4)
    for i in range(30):
        a = 2 * math.pi * i / 30 - math.pi / 2
        d.line([(c + math.cos(a) * 116, c + 80 + math.sin(a) * 116), (c + math.cos(a) * (96 if i % 5 == 0 else 106), c + 80 + math.sin(a) * (96 if i % 5 == 0 else 106))], fill=(60, 56, 52), width=4)
    # kim phụ, kim chính
    d.line([(c, c + 80), (c + 62, c + 30)], fill=(30, 28, 26), width=7)
    a = math.radians(38 - 90)
    d.line([(c - math.cos(a) * 90, c - math.sin(a) * 90), (c + math.cos(a) * 430, c + math.sin(a) * 430)], fill=(178, 63, 53), width=11)
    d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=(60, 56, 52))
    luu(im.filter(ImageFilter.GaussianBlur(.8)), 'dong-ho.png')


if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True)
    viec = dict(vua=vua, san=san, bang=ban_phan_canh, kich=kich_ban, lich=lich_quay, mau=mau_mau, dong=dong_ho)
    for k in (sys.argv[2:] or viec):
        viec[k]()
