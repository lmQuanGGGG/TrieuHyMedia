# -*- coding: utf-8 -*-
"""Tự sinh mọi ảnh dán trong cảnh: vân gỗ, sàn, thảm, trang kịch bản, tờ phân cảnh bút chì, thẻ màu, nhãn hộp, vườn đêm.
  python hinh_ve.py <thư-mục-ra> [tên ...]     (cần numpy, pillow, scipy, opencv)
Nét bút chì lấy từ ảnh thật trong kho mã, cách làm chép từ cảnh kệ đồ nghề."""
import sys, os, math, io, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

KHO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RA = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else os.environ.get('TEX', '/tmp/tex')
MAU = dict(reu=(18, 58, 50), cam=(198, 87, 43), xam=(170, 183, 154), do=(178, 63, 53), dem=(14, 35, 56), giay=(244, 241, 234))
NHANH_CHIEU_SAU = 'origin/wang_devops/sleepy-wright-w0eo70'      # nơi có ảnh chiều sâu của các ảnh thật


def tim(p):
    for q in (p, p.replace('public/home/', 'public/')):
        if os.path.exists(os.path.join(KHO, q)):
            return os.path.join(KHO, q)
    raise FileNotFoundError(p)


def luu(a, ten, bit16=False):
    p = os.path.join(RA, ten)
    if isinstance(a, Image.Image):
        a.save(p + '.tam.png')
    else:
        a = np.clip(a, 0, 1)
        a = (a * 65535 + .5).astype(np.uint16) if bit16 else (a * 255 + np.random.RandomState(0).rand(*a.shape[:2], *([1] * (a.ndim - 2)))).clip(0, 255).astype(np.uint8)
        cv2.imwrite(p + '.tam.png', a[..., ::-1] if a.ndim == 3 else a, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    os.replace(p + '.tam.png', p)
    print(ten, a.size if isinstance(a, Image.Image) else a.shape, flush=True)


def nhieu(h, w, buoc, rs, lap=False, lapx=False):
    """Nhiễu mượt 0..1: buoc = cỡ hạt (điểm ảnh), có thể là (dọc, ngang). lap: lặp cả hai chiều, lapx: chỉ lặp ngang."""
    by, bx = buoc if isinstance(buoc, tuple) else (buoc, buoc)
    gy, gx = max(2, int(round(h / by))), max(2, int(round(w / bx)))
    g = rs.rand(gy, gx).astype(np.float32)
    p = 3
    g = np.pad(g, ((p, p), (0, 0)), mode='wrap' if lap else 'reflect' if gy > p else 'edge')
    g = np.pad(g, ((0, 0), (p, p)), mode='wrap' if (lap or lapx) else 'reflect' if gx > p else 'edge')
    sy, sx = h / gy, w / gx
    if sy < 1.01 and sx < 1.01:
        return g[p:p + h, p:p + w]
    # cv2.resize tính hệ số bằng số thực; warpAffine làm tròn 1/32 ô nên vân kéo dài bị bậc thang
    a = cv2.resize(g, (int(round((gx + 2 * p) * sx)), g.shape[0]), interpolation=cv2.INTER_CUBIC)[:, int(round(p * sx)):][:, :w]
    a = cv2.resize(np.ascontiguousarray(a), (w, int(round((gy + 2 * p) * sy))), interpolation=cv2.INTER_CUBIC)[int(round(p * sy)):][:h]
    return np.clip(a, 0, 1)


def fbm(h, w, buoc, rs, lop=4, giam=.55, **k):
    by, bx = buoc if isinstance(buoc, tuple) else (buoc, buoc)
    a, s, t = 0, 1., 0
    for i in range(lop):
        a = a + s * nhieu(h, w, (max(1, by / 2 ** i), max(1, bx / 2 ** i)), rs, **k)
        t += s
        s *= giam
    return a / t


def bac(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tron(t, a, b):
    t = t[..., None] if np.ndim(t) == 2 else t
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


# ---------------------------------------------------------------- gỗ
OC_CHO = dict(toi=(.215, .138, .092), giua=(.385, .262, .180), sang=(.535, .390, .278), lo=(.115, .070, .046))
SOI = dict(toi=(.300, .222, .160), giua=(.455, .352, .262), sang=(.585, .470, .362), lo=(.185, .130, .092))


def tam_van(h, w, R, rs, bang, y0=None, sau=None, vong=2.9, bien=1., lapx=False, canh=0):
    """Một tấm ván h x w điểm, R điểm/mm, thớ chạy ngang. Vòng năm là mặt trụ quanh tim gỗ nên ra vân núi ở giữa ván, vân thẳng ở mép.
    canh: số hàng cuối thuộc cạnh trước (nhìn thẳng vào chiều dày). Trả màu, độ nhám, cao độ."""
    y = (np.arange(h, dtype=np.float32) / R)[:, None]                       # mm
    x = (np.arange(w, dtype=np.float32) / R)[None]
    H = h / R
    y0 = H * rs.uniform(-.35, 1.35) if y0 is None else y0
    sau = rs.uniform(45, 150) if sau is None else sau
    z = np.maximum(0, y - (H - canh / R)) if canh else 0
    yy = np.minimum(y, H - canh / R) if canh else y
    uon = 26 * bien * (nhieu(h, w, (h * .9, 620 * R), rs, lapx=lapx) - .5) + 7 * bien * (nhieu(h, w, (60 * R, 210 * R), rs, lapx=lapx) - .5) \
        + 1.7 * (nhieu(h, w, (14 * R, 60 * R), rs, lapx=lapx) - .5) + .5 * (nhieu(h, w, (4 * R, 26 * R), rs, lapx=lapx) - .5)
    r = np.sqrt((yy - y0) ** 2 + (sau + z) ** 2) + uon + (0 if lapx else rs.uniform(-.012, .012) * x)
    t = r / vong
    n1 = rs.rand(4096)
    t = t + .9 * np.interp(t * .37, np.arange(4096) - 2048, n1)              # vòng rộng hẹp không đều
    k = np.floor(t)
    f = t - k
    dam = rs.rand(8192)[(k.astype(np.int64)) % 8192]
    dam2 = rs.rand(8192)[(k.astype(np.int64) // 5) % 8192]
    p = f ** 2.6 * (1 - bac(f, .955, 1.0)) * (.35 + .65 * dam)              # gỗ muộn sẫm dần rồi dứt
    soi = fbm(h, w, (2.6 * R, 170 * R), rs, 3, .62, lapx=lapx)               # thớ dọc
    soi2 = nhieu(h, w, (max(1, .55 * R), 46 * R), rs, lapx=lapx)
    lon = nhieu(h, w, (34 * R, 420 * R), rs, lapx=lapx)
    may = nhieu(h, w, (90 * R, 130 * R), rs, lapx=lapx)
    D = .60 * p + .30 * bac(soi, .30, .74) + .10 * soi2 + .40 * (lon - .45) + .24 * (dam2 - .5) + .12 * (may - .5)
    D = np.clip(D + .06, 0, 1)
    c = np.where((D < .5)[..., None], tron(np.clip(D * 2, 0, 1), bang['sang'], bang['giua']), tron(np.clip(D * 2 - 1, 0, 1), bang['giua'], bang['toi']))
    # lỗ mạch: vệt mảnh sẫm dọc thớ, mềm, thưa; dày hơn ở đầu mỗi vòng
    m1 = nhieu(h, w, (max(1., .42 * R), 4.6 * R), rs, lapx=lapx)
    m2 = nhieu(h, w, (max(1., .55 * R), 9 * R), rs, lapx=lapx)
    mat = .09 * (1 - f) * (.4 + .6 * dam)
    lo = np.maximum(bac(m1, .84 - mat, 1.0 - mat), .75 * bac(m2, .86 - mat, 1.0 - mat))
    c = tron(.36 * lo, c, bang['lo'])
    # ánh lụa: dải sáng tối nhẹ ngang thớ
    lua = nhieu(h, w, (55 * R, 24 * R), rs, lapx=lapx)
    c = c * (1 + .10 * (lua - .5) + .05 * (nhieu(h, w, (max(1, .5 * R), 3 * R), rs, lapx=lapx) - .5))[..., None]
    cao = .75 - .45 * lo - .10 * p + .05 * (soi2 - .5)
    nham = .40 + .16 * lo + .06 * (soi - .5) - .04 * p
    return c.astype(np.float32), nham.astype(np.float32), cao.astype(np.float32)


def go_ban():
    """Mặt bàn óc chó 3,0 x 0,95 m ghép bảy ván dọc, kèm cạnh trước 45 mm ở mép dưới ảnh. Hàng 0 là mép sau bàn."""
    rs = np.random.RandomState(41)
    R = 2.6                                    # điểm / mm
    W, H, C = int(3000 * R), int(950 * R), int(45 * R)
    rong = np.array([128, 142, 118, 151, 134, 122, 155.])
    rong = np.round(rong / rong.sum() * H).astype(int)
    rong[-1] += H - rong.sum()
    mau, nham, cao = [], [], []
    for i, b in enumerate(rong):
        cuoi = i == len(rong) - 1
        h = b + (C if cuoi else 0)
        c, n, z = tam_van(h, W, R, rs, OC_CHO, y0=b / R * [.55, -.4, .42, 1.3, .60, .48, .40][i], sau=[70, 55, 95, 60, 120, 60, 85][i], vong=[3.0, 2.4, 3.3, 2.6, 3.4, 2.7, 3.1][i], canh=C if cuoi else 0)
        k = [1.0, .90, 1.04, .95, 1.06, .92, 1.0][i]
        c = c * k * np.array([1, 1 + .012 * rs.randn(), 1 + .02 * rs.randn()])
        d = np.arange(h) / R
        ke = np.exp(-(d / .35) ** 2) * (i > 0) + np.exp(-((b / R - d) / .35) ** 2) * (not cuoi)      # mạch ghép ván
        c = c * (1 - .38 * ke)[:, None, None]
        z = z - .35 * ke[:, None]
        mau.append(c); nham.append(n); cao.append(z)
    c, n, z = np.concatenate(mau), np.concatenate(nham), np.concatenate(cao)
    h, w = n.shape
    # dấu dùng: vệt lau, chỗ tì tay bóng hơn, vài vòng đáy cốc rất nhạt, xước mảnh
    lau = fbm(h, w, (60 * R, 200 * R), rs, 4, .6)
    n = n + .13 * (lau - .5)
    tay = np.zeros((h, w), np.float32)
    for x, y, r in ((1750, 905, 210), (1420, 912, 150), (1980, 900, 160), (560, 860, 130)):
        yy, xx = np.ogrid[:h, :w]
        tay = np.maximum(tay, np.exp(-(((xx / R - x) / r) ** 2 + ((yy / R - y) / 60) ** 2)))
    n = n - .09 * tay * (.4 + .6 * nhieu(h, w, 9 * R, rs))
    im = Image.new('L', (w // 2, h // 2), 0)
    d = ImageDraw.Draw(im)
    for x, y, r, m in ((392, 640, 39, 120), (355, 566, 39, 70)):
        d.arc([(x - r) * R / 2, (y - r) * R / 2, (x + r) * R / 2, (y + r) * R / 2], rs.uniform(0, 90), rs.uniform(200, 340), fill=m, width=int(2.2 * R / 2))
    vong = cv2.resize(cv2.GaussianBlur(np.asarray(im, np.float32), (0, 0), 1.2), (w, h)) / 255 * (.3 + .7 * nhieu(h, w, 14 * R, rs))
    c = c * (1 - .05 * vong)[..., None]
    n = n + .08 * vong
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(170):
        x, y, a, l = rs.uniform(0, w), rs.uniform(0, H), rs.normal(0, .9), rs.uniform(8, 90) * R
        P = [(x + l * t * math.cos(a + .25 * t), y + l * t * math.sin(a + .25 * t)) for t in np.linspace(0, 1, 9)]
        d.line(P, fill=int(rs.uniform(30, 130)), width=1)
    x = np.asarray(im, np.float32) / 255
    c = c * (1 + .16 * x)[..., None]
    n = n + .10 * x
    luu(c, 'go-ban.png')
    luu(np.stack([n, z, np.zeros_like(n)], -1), 'go-ban-be-mat.png')


def go_oc():
    """Vân óc chó thẳng cho nan tường, kệ, loa, giá: 2,0 x 1,0 m, lặp theo chiều dọc thớ, 8 ván."""
    rs = np.random.RandomState(52)
    R = 2.0
    W, H = int(2048 * R), int(1024 * R)
    mau, bm = [], []
    for i in range(8):
        h = H // 8
        thang = i % 4 != 2
        c, n, z = tam_van(h, W, R, rs, OC_CHO, y0=(h / R) * (rs.choice([-1.3, 2.2]) if thang else .5), sau=rs.uniform(20, 60) if thang else 80, vong=rs.uniform(2., 3.), bien=.45, lapx=True)
        mau.append(c * (1 + .05 * rs.randn())); bm.append(np.stack([n, z, np.zeros_like(n)], -1))
    luu(np.concatenate(mau), 'go-oc.png')
    luu(np.concatenate(bm), 'go-oc-be-mat.png')


def go_san():
    """Vân sồi hun khói cho thanh sàn: 2,0 x 1,0 m, lặp dọc thớ, 8 ván."""
    rs = np.random.RandomState(63)
    R = 1.6
    W, H = int(2560 * R), int(1280 * R)
    mau, bm = [], []
    for i in range(10):
        h = H // 10
        c, n, z = tam_van(h, W, R, rs, SOI, y0=(h / R) * rs.uniform(-1.5, 2.5), sau=rs.uniform(30, 120), vong=rs.uniform(2.6, 4.4), bien=.7, lapx=True)
        mau.append(c * (1 + .06 * rs.randn())); bm.append(np.stack([n, z, np.zeros_like(n)], -1))
    luu(np.concatenate(mau), 'go-san.png')
    luu(np.concatenate(bm), 'go-san-be-mat.png')


# ---------------------------------------------------------------- bút chì
def chieu_sau(ho):
    """Ảnh chiều sâu của ảnh thật: có sẵn trong kho mã, hoặc lấy từ nhánh kệ đồ nghề."""
    p = f'renders/chieu-sau/anh/{ho}.webp'
    if os.path.exists(os.path.join(KHO, p)):
        return Image.open(os.path.join(KHO, p)).convert('L')
    try:
        return Image.open(io.BytesIO(subprocess.run(['git', '-C', KHO, 'show', f'{NHANH_CHIEU_SAU}:{p}'], capture_output=True, check=True).stdout)).convert('L')
    except (subprocess.CalledProcessError, OSError):
        return None


def net_chi(anh, ho=None, W=1400, rs=None, dam=1.0, cat=None):
    """Biến ảnh công ty thành tranh phân cảnh bút chì: viền theo mép và chiều sâu, đánh bóng bằng nét gạch chéo. Trả độ đậm chì 0..1."""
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
        return cv2.remap(a.astype(np.float32), xx + rung2, yy + rung, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.medianBlur(cv2.resize((g * 255).astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_AREA), 7).astype(np.float32) / 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
    s = 2.4
    bl = lambda a, q: cv2.GaussianBlur(a, (0, 0), q)
    d = bl(m, s) - .985 * bl(m, s * 1.6)
    vien = 1 - np.clip(1 + np.tanh(70 * (d - .0005)), 0, 1)
    vien = bl(np.clip(vien, 0, 1).astype(np.float32), .9)
    z = chieu_sau(ho) if ho else None
    if z is not None:
        if cat:
            w, h = z.size
            z = z.crop((int(cat[0] * w), int(cat[1] * h), int(cat[2] * w), int(cat[3] * h)))
        z = np.asarray(z.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        k = np.ones((5, 5), np.uint8)
        e = cv2.dilate(z, k) - cv2.erode(z, k)
        vien = np.maximum(vien, bl(np.clip((e - .035) / .06, 0, 1), 1.1))
    vien = lay(vien)
    t = bl(m, 9)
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
    return np.clip((np.clip(vien, 0, 1) * .95 + toi) * hat * dam, 0, .93)


def giay_nen(h, w, rs, mau=(.955, .938, .895)):
    a = 1 + .018 * (nhieu(h, w, 60, rs) - .5) + .03 * (nhieu(h, w, 2.5, rs) - .5) - .02 * nhieu(h, w, 300, rs)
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


def tron_net(P, n=6):
    """Catmull-Rom qua các điểm 2D."""
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    ra = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n):
            t = k / n
            ra.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return ra + [tuple(P[-2])]


def chu_mo(d, x, y, w, rs, cao=9, m=(120, 114, 106)):
    """Dòng chữ viết tay giả: nét liền từng tiếng, hơi ngả, có nét cao nét thấp; không đọc được."""
    c = x
    while c < x + w - cao:
        P, u = [(c, y)], c
        for _ in range(rs.randint(2, 6)):
            b = cao * rs.uniform(.38, .62)
            h = cao * (rs.uniform(.85, 1.05) if rs.rand() < .22 else rs.uniform(.38, .52))
            x1 = cao * .16 if h > cao * .7 else 0
            P += [(u + b * .45 + h * .22, y - h), (u + b * .30 + x1 * .2, y - h * .45), (u + b * .62, y + rs.uniform(-.02, .05) * cao)]
            if rs.rand() < .12:
                P += [(u + b * .50, y + cao * .42), (u + b * .25, y + cao * .30)]
            u += b
            if u > x + w:
                break
        P.append((u + cao * .15, y - cao * .12))
        d.line(tron_net(P, 5), fill=m, width=max(1, int(round(cao * .13))), joint='curve')
        c = u + cao * rs.uniform(.45, .75)


def phong_may(c):
    from PIL import ImageFont
    for p in ('/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', '/usr/share/fonts/truetype/freefont/FreeMono.ttf', '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, int(c))
    return ImageFont.load_default(int(c))


CANH = [  # (ảnh thật, tên chiều sâu, vùng cắt)
    ('public/home/careers-shoot.webp', 'careers-shoot', None),
    ('public/home/careers-team-moment.webp', 'careers-team-moment', (0, .40, 1, .775)),
    ('public/hy-garden/front-yard.jpg', 'front-yard', (0, .18, 1, .93)),
    ('public/home/careers-hero-creator.jpg', 'careers-hero-creator', (0, .06, 1, .51)),
    ('public/hy-garden/upstairs-workspace.jpg', 'upstairs-workspace', (0, .10, 1, .85)),
    ('public/home/careers-shoot.webp', 'careers-shoot', (.50, .02, 1, .52)),
]


def phan_canh():
    """Sáu tờ phân cảnh khổ ngang 200 x 140 mm: một khung hình bút chì, ô số cảnh, hai dòng ghi chú, một mũi tên hướng máy."""
    rs = np.random.RandomState(21)
    R = 8.0
    for i, (a, h, c) in enumerate(CANH):
        W, H = int(200 * R), int(140 * R)
        im = giay_nen(H, W, rs, [(.955, .938, .895), (.945, .930, .892), (.960, .944, .906)][i % 3])
        X, Y, L = int(15 * R), int(11 * R), int(170 * R)
        K = int(L * 9 / 16)
        g = net_chi(a, h, 1360, np.random.RandomState(50 + i), 1.0, c)
        g = cv2.resize(g, (L, int(g.shape[0] * L / g.shape[1])), interpolation=cv2.INTER_AREA)
        s = max(0, (g.shape[0] - K) // 2)
        g = g[s:s + K]
        nhoe = np.zeros((H, W), np.float32)                                  # chì lem nhẹ quanh khung
        nhoe[Y:Y + g.shape[0], X:X + L] = g
        nhoe = cv2.GaussianBlur(nhoe, (0, 0), 7) * .10
        im = im * (1 - nhoe[..., None])
        im[Y:Y + g.shape[0], X:X + L] *= 1 - g[..., None] * np.array([.86, .87, .88])
        im = Image.fromarray((im * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        w0 = int(.55 * R)
        for p, q in (((X, Y), (X + L, Y)), ((X + L, Y), (X + L, Y + K)), ((X + L, Y + K), (X, Y + K)), ((X, Y + K), (X, Y))):
            net_tay(d, p, q, rs, w0, (62, 59, 56))
        y = Y + K + 8 * R
        net_tay(d, (X, y - 3.6 * R), (X + 13 * R, y - 3.6 * R), rs, 2, (90, 86, 82), 1)
        net_tay(d, (X, y + 4.6 * R), (X + 13 * R, y + 4.6 * R), rs, 2, (90, 86, 82), 1)
        net_tay(d, (X, y - 3.6 * R), (X, y + 4.6 * R), rs, 2, (90, 86, 82), 1)
        net_tay(d, (X + 13 * R, y - 3.6 * R), (X + 13 * R, y + 4.6 * R), rs, 2, (90, 86, 82), 1)
        chu_mo(d, X + 3 * R, y + .6 * R, 7 * R, rs, 3.0 * R, (74, 70, 66))
        for j in range(3):
            chu_mo(d, X + 19 * R, y + (j * 5.6 - 1.5) * R, L * rs.uniform(.45, .80), rs, 2.1 * R, (104, 99, 93))
        x0, y0, x1, y1 = [(.30, .82, .66, .77), (.24, .70, .30, .40), (.72, .84, .40, .80), (.2, .62, .42, .70), (.75, .72, .52, .60), (.30, .86, .62, .86)][i]
        A, B = (X + x0 * L, Y + y0 * K), (X + x1 * L, Y + y1 * K)
        net_tay(d, A, B, rs, int(.9 * R), (186, 92, 54), 2, 3)
        g = math.atan2(B[1] - A[1], B[0] - A[0])
        for s in (-1, 1):
            net_tay(d, B, (B[0] - 5 * R * math.cos(g + s * .55), B[1] - 5 * R * math.sin(g + s * .55)), rs, int(.9 * R), (186, 92, 54), 1, 1)
        luu(im.filter(ImageFilter.GaussianBlur(.7)), f'phan-canh-{i}.png')


TRANG = [  # (loại, lời): 0 đề cảnh, 1 hành động, 2 tên nhân vật, 3 lời thoại, 4 chỉ dẫn
    (0, '12. NGOẠI. BÃI BIỂN - RẠNG SÁNG'),
    (1, 'Biển còn tối. Một vệt sáng mỏng nằm ngang chân trời. Người quay phim chống chân máy xuống cát, chờ.'),
    (1, 'Phía sau, hai người trong đoàn chuyền nhau cốc cà phê nóng. Không ai nói gì.'),
    (2, 'LÂM'), (4, '(khẽ)'), (3, 'Còn bảy phút nữa.'),
    (2, 'THẢO'), (3, 'Đủ để thử một lần.'),
    (1, 'Thảo bước ra mép nước. Sóng chạm mũi giày. Cô quay lại nhìn ống kính.'),
    (0, '13. NỘI. PHÒNG DỰNG - ĐÊM'),
    (1, 'Màn hình sáng. Cảnh bãi biển chạy chậm từng khung. Một bàn tay đặt lên núm xoay, dừng lại.'),
    (2, 'LÂM (NGOÀI HÌNH)'), (3, 'Giữ cô ấy thêm ba giây. Đừng cắt vội.'),
    (1, 'Khung hình đứng yên. Tiếng sóng vẫn còn.'),
    (2, 'THẢO'), (3, 'Ba giây ấy dài lắm đấy.'),
    (2, 'LÂM'), (3, 'Dài thì người xem mới kịp nhớ.'),
    (0, '14. NGOẠI. SÂN VƯỜN - TỐI'),
    (1, 'Dây đèn vừa bật. Cả đoàn ngồi quanh chiếc bàn gỗ, xem lại những gì đã quay trong ngày.'),
    (2, 'THẢO'), (3, 'Đoạn này. Đúng đoạn này.'),
    (1, 'Không ai nhắc ai, cả bàn lặng yên xem tới hết.'),
    (0, '15. NỘI. XE CỦA ĐOÀN - SÁNG SỚM'),
    (1, 'Thùng máy xếp chật ghế sau. Đài rè rè báo thời tiết. Lâm tựa đầu vào cửa kính, mắt vẫn mở.'),
    (2, 'LÂM'), (3, 'Hôm nay có nắng.'),
]


def kich_ban():
    """Trang kịch bản đánh máy: đúng khổ kịch bản phim (đề cảnh, hành động, tên nhân vật, thoại). Phông đều nét, mực ruy băng xám không đều;
    ở cỡ dựng hình chỉ còn là những vệt xám."""
    rs = np.random.RandomState(33)
    R = 9
    for ten, mau, k0 in (('kb-trang.png', (.955, .940, .900), 0), ('kb-trang2.png', (.950, .934, .890), 9)):
        W, H = 210 * R, 297 * R
        muc = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(muc)
        f = phong_may(5.2 * R)
        b = f.getlength('0')
        def dong(x, y, t):
            for i, c in enumerate(t):
                if c != ' ':
                    d.text((x * R + i * b + rs.normal(0, .25), y * R + rs.normal(0, .35)), c, fill=int(rs.uniform(205, 255)), font=f, anchor='ls', stroke_width=2)
        dong(181, 17, '%d.' % (7 + k0))
        y = 29.
        for loai, t in (TRANG[k0:] + TRANG[:k0]) * 2:
            x, rong = [(32, 50), (32, 49), (88, 25), (60, 29), (74, 21)][loai]
            t = t.split()
            while t:
                q = ''
                while t and len(q) + len(t[0]) + 1 <= rong:
                    q += t.pop(0) + ' '
                dong(x, y, q)
                y += 5.3
            y += 5.3 if loai in (0, 1, 3) else 0
            if y > 279:
                break
        im = giay_nen(H, W, rs, mau)
        m = np.asarray(muc.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255 * (.80 + .35 * (nhieu(H, W, 40, rs) - .5) + .30 * (nhieu(H, W, 3, rs) - .5))
        im = im * (1 - np.clip(m, 0, 1)[..., None] * np.array([.95, .953, .956]))
        im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for yy, x1 in ((67.6, 112), (147.3, 128)):                                 # bút chì gạch dưới, vạch lề, ghi chú bên lề
            net_tay(d, (32 * R, yy * R), (x1 * R, (yy + .6) * R), rs, 3, (128, 121, 114), 1, 2)
        net_tay(d, (27 * R, 92 * R), (27 * R, 128 * R), rs, 5, (178, 96, 64), 2, 2)
        chu_mo(d, 7 * R, 104 * R, 17 * R, rs, 3.4 * R, (176, 100, 70))
        chu_mo(d, 7 * R, 111 * R, 13 * R, rs, 3.4 * R, (176, 100, 70))
        luu(im.filter(ImageFilter.GaussianBlur(.6)), ten)


def the_mau():
    """Sáu thẻ màu công ty: mảng màu phẳng, chân thẻ ngà có hai vạch chữ mờ. Một ảnh gồm sáu ô."""
    rs = np.random.RandomState(5)
    R = 14
    w, h = 44 * R, 74 * R
    ra = []
    for k in ('reu', 'xam', 'giay', 'cam', 'do', 'dem'):
        im = Image.fromarray((giay_nen(h, w, rs, (.945, .932, .900)) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, int(56 * R)), fill=MAU[k])
        chu_mo(d, 5 * R, 62.5 * R, 22 * R, rs, 2.4 * R, (104, 100, 94))
        chu_mo(d, 5 * R, 67.6 * R, 13 * R, rs, 1.9 * R, (146, 140, 132))
        a = np.asarray(im).astype(np.float32) / 255
        a *= (1 + .03 * (nhieu(h, w, 2.6, rs) - .5) + .025 * (nhieu(h, w, 120, rs) - .5))[..., None]
        ra.append(a)
    luu(np.concatenate(ra, 1), 'the-mau.png')


def vuon():
    """Vườn ngoài cửa: ảnh sân trước làm tối, mờ nhẹ như nằm ngoài vùng nét; bóng đèn còn sáng. Phòng kính phía xa giữ nguyên đèn, bàn ghế, chậu cây,
    chỉ xoá bảng tên trên tường và tắt màn hình treo ở đó, để không tên hiệu nào lọt vào cảnh."""
    a = np.asarray(Image.open(tim('public/hy-garden/front-yard.jpg')).convert('RGB')).astype(np.float32) / 255
    h, w = a.shape[:2]
    l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    # bảng tên: lấp bằng màu tường hai bên
    x0, x1, y0, y1 = 625, 711, 502, 529
    t, p = l[y0:y1, x0 - 7:x0 - 1].mean(1)[:, None], l[y0:y1, x1:x1 + 4].mean(1)[:, None]
    s = np.linspace(0, 1, x1 - x0)[None, :, None]
    l[y0:y1, x0:x1] = t * (1 - s) + p * s
    # màn hình treo: mặt kính đen, hơi hắt ánh bàn gỗ ở phía dưới
    s = np.linspace(0, 1, 53)[:, None, None]
    l[530:583, 612:721] = np.array([.010, .011, .014]) + s ** 2 * np.array([.030, .019, .010])
    # trong phòng kính sáng hơn sân: hạ xuống cho dịu, đèn thả vẫn sáng
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    duoi = np.where(xx < 655, 700, 722)
    m = np.clip(np.minimum(np.minimum(xx - 364, 850 - xx), np.minimum(yy - 444, duoi - yy)) / 8 + .5, 0, 1)
    y = l.mean(2)
    l *= (1 - .34 * m * (1 - bac(y, .80, .95)))[..., None]
    y = l.mean(2)
    sang = bac(y, .55, .95)[..., None]                                        # chỉ giữ bóng đèn thật sáng
    toi = l ** 1.25 * .42
    l = toi * (1 - sang) + l * (1 + 5.0 * sang) * sang
    l = cv2.GaussianBlur(l, (0, 0), 2.6)
    y = l.mean(2, keepdims=True)
    l = (y + (l - y) * .85) * np.array([.77, 1.0, .82])                       # đêm vàng dịu, bớt cam để dây bóng đèn nổi lên
    np.save(os.path.join(RA, 'vuon.npy'), l.astype(np.float32))
    e = np.clip(l / 6., 0, 1) ** (1 / 2.2)
    luu(e, 'vuon.png', True)                                                  # 16 bit, giá trị = (sáng / 6) ^ (1/2,2)


def tham():
    """Thảm dệt sợi thô xám, ô lặp 0,48 m: sợi ngang luồn sợi dọc, mỗi sợi to nhỏ và đậm nhạt khác nhau. Kênh: màu, cao độ."""
    rs = np.random.RandomState(71)
    N, k = 2304, 64                                                           # 64 sợi mỗi chiều, 7,5 mm một sợi
    p = N / k
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    x = x + 7 * (nhieu(N, N, 90, rs, True) - .5) + 3 * (nhieu(N, N, 30, rs, True) - .5)
    y = y + 7 * (nhieu(N, N, 90, rs, True) - .5) + 3 * (nhieu(N, N, 30, rs, True) - .5)
    u, v = x / p, y / p
    i, j = np.floor(u).astype(int) % k, np.floor(v).astype(int) % k
    fu, fv = u - np.floor(u) - .5, v - np.floor(v) - .5
    kieu = ((i + 2 * j) % 4 < 2)                                              # vân chéo hai trên hai dưới
    ra, rb = rs.rand(k), rs.rand(k)
    day1 = np.sqrt(np.clip(1 - (fv / .50) ** 2, 0, 1)) * (.86 + .28 * ra[j])
    day2 = np.sqrt(np.clip(1 - (fu / .50) ** 2, 0, 1)) * (.86 + .28 * rb[i])
    len1 = .5 + .5 * np.cos(math.pi * fu)
    len2 = .5 + .5 * np.cos(math.pi * fv)
    cao = np.where(kieu, day1 * (.55 + .45 * len1), day2 * (.55 + .45 * len2) * .94)
    xoan1 = .5 + .5 * np.sin(2 * math.pi * (u * 3.0 + fv * 1.6))
    xoan2 = .5 + .5 * np.sin(2 * math.pi * (v * 3.0 + fu * 1.6))
    soi = np.where(kieu, xoan1, xoan2)
    lon = nhieu(N, N, 3.2, rs, True)
    cao = cao * (.88 + .12 * soi) + .10 * (lon - .5) + .05 * (nhieu(N, N, 1.6, rs, True) - .5)
    sac = np.where(kieu, ra[j], rb[i]) * .55 + .45 * nhieu(N, N, (26, 26), rs, True)
    c = tron(np.clip(sac, 0, 1), (.330, .318, .300), (.520, .500, .470))
    c = c * (.55 + .45 * np.clip(cao, 0, 1) ** .7)[..., None] * (1 + .22 * (lon - .5))[..., None]
    luu(c, 'tham.png')
    luu(np.clip(cao * .85 + .05, 0, 1), 'tham-cao.png', True)


def nhan():
    """Nhãn giấy cho hộp phim, hộp thiếc, gáy sách, bảng lắp: chỉ có khung, vạch kẻ và vệt chữ, không tên hiệu."""
    rs = np.random.RandomState(8)
    R = 10
    # nhãn hộp phim 90 x 60 mm
    for i, m in enumerate(((.90, .87, .79), (.86, .82, .72), (.88, .86, .80))):
        W, H = 90 * R, 60 * R
        im = Image.fromarray((giay_nen(H, W, rs, m) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        t = [(150, 74, 44), (32, 70, 62), (62, 58, 54)][i]
        d.rectangle((3 * R, 3 * R, W - 3 * R, H - 3 * R), outline=t, width=5)
        d.rectangle((3 * R, 3 * R, W - 3 * R, 13 * R), fill=t)
        for y in (24, 34, 44, 53):
            d.line((7 * R, y * R, W - 7 * R, y * R), fill=(150, 142, 128), width=2)
            chu_mo(d, 9 * R, (y - 2.6) * R, rs.uniform(30, 66) * R, rs, 3.2 * R, (70, 66, 62))
        luu(im.filter(ImageFilter.GaussianBlur(.8)), f'nhan-{i}.png')
    # mặt bảng lắp 250 x 180 mm: nền đen mờ, kẻ ô trắng, phấn đã lau nhiều lần
    from PIL import ImageFont
    W, H = 250 * R // 2, 180 * R // 2
    r = R / 2
    n = .055 + .035 * fbm(H, W, 90, rs, 5) + .055 * bac(fbm(H, W, (26, 150), rs, 4), .50, .76)
    im = Image.fromarray((np.stack([n * 255] * 3, -1)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    k = (196, 190, 178)
    for y in (34, 74, 106, 138):
        d.line((6 * r, y * r, W - 6 * r, y * r), fill=k, width=4)
    for x0, y0, y1 in ((88, 34, 74), (168, 34, 74), (125, 106, 138), (125, 138, 176)):
        d.line((x0 * r, y0 * r, x0 * r, y1 * r), fill=k, width=4)
    d.rectangle((6 * r, 5 * r, W - 6 * r, H - 4 * r), outline=k, width=4)
    f = [p for p in ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(p)]
    f = ImageFont.truetype(f[0], int(4.6 * r)) if f else ImageFont.load_default(int(4.6 * r))
    for x, y, t in ((10, 8, 'PHIM'), (10, 37, 'CUỘN'), (92, 37, 'CẢNH'), (172, 37, 'LẦN'), (10, 77, 'ĐẠO DIỄN'), (10, 109, 'QUAY PHIM'), (129, 109, 'ỐNG KÍNH'), (10, 141, 'NGÀY'), (129, 141, 'TỐC ĐỘ')):
        d.text((x * r, y * r), t, fill=(184, 178, 166), font=f)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
    SO = {'1': [[(.28, .78), (.52, 1), (.50, .5), (.48, 0)]], '2': [[(.10, .78), (.28, .99), (.58, .98), (.70, .76), (.52, .46), (.26, .20), (.06, .02), (.40, .04), (.80, .02)]],
          '3': [[(.12, .92), (.42, 1), (.70, .84), (.58, .60), (.32, .53), (.66, .44), (.76, .20), (.48, .0), (.10, .10)]], '4': [[(.52, 1), (.30, .62), (.06, .34), (.45, .33), (.82, .35)], [(.60, .62), (.58, .3), (.56, -.04)]],
          '5': [[(.74, .99), (.24, .98), (.20, .60), (.52, .62), (.74, .40), (.60, .08), (.10, .06)]], '6': [[(.66, .98), (.30, .72), (.12, .32), (.30, .02), (.64, .08), (.70, .36), (.44, .50), (.16, .32)]],
          '7': [[(.08, .96), (.44, .99), (.78, .97), (.52, .52), (.34, 0)], [(.24, .50), (.66, .53)]], 'A': [[(.04, 0), (.24, .5), (.42, 1), (.58, .5), (.78, 0)], [(.18, .36), (.66, .38)]], '.': [[(.18, .02), (.24, .05)]], 'm': []}
    ph = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ph)
    for x, y, c, t in ((34, 70, 26, 'A7'), (112, 70, 26, '12'), (196, 70, 26, '3'), (52, 170, 17, '26.12'), (170, 170, 17, '24')):
        for ch in t:
            for net in SO[ch]:
                P = tron_net([((x + (u + .10 * v) * c * .80 + rs.normal(0, .25)) * r, (y - v * c + rs.normal(0, .25)) * r) for u, v in net], 7)
                for _ in range(2):
                    q = rs.normal(0, .7, 2)
                    d.line([(u + q[0], v + q[1]) for u, v in P], fill=235, width=int(1.5 * r), joint='curve')
            x += c * (.80 if ch != '.' else .42)
    hat = bac(nhieu(H, W, 2.2, rs), .22, .62) * (.62 + .5 * nhieu(H, W, 14, rs))
    ph = np.asarray(ph.filter(ImageFilter.GaussianBlur(.9)), np.float32) / 255
    a = a * (.80 + .30 * nhieu(H, W, 5, rs))[..., None]
    a = tron(np.clip(ph * hat, 0, 1) * .92 + .10 * cv2.GaussianBlur(ph, (0, 0), 9), a, (.86, .845, .81))
    luu(a, 'bang-lap.png')


def chu_phim():
    """Chữ trên bàn phím: xám nhạt, chỉ nằm trong hình. Một ảnh phủ cả vùng phím."""
    from PIL import ImageFont
    import bo_phim
    rs = np.random.RandomState(3)
    R = 9
    W, H = int(bo_phim.RONG * R), int(bo_phim.SAU * R)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    def f(c):
        for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
            if os.path.exists(p):
                return ImageFont.truetype(p, int(c * R))
        return ImageFont.load_default(int(c * R))
    f1, f2 = f(3.9), f(2.35)
    for t, x, y, w, s in bo_phim.phim():
        if not t:
            continue
        mot = len(t) == 1
        X, Y = (x + w / 2) * R, H - (y + s / 2) * R
        if not mot and w > 20:
            d.text(((x + 2.2) * R, H - (y + 2.6) * R), t.lower(), fill=205, font=f2, anchor='ls')
        else:
            d.text((X, Y), t, fill=225, font=f1 if mot else f2, anchor='mm')
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
    a = a * (.75 + .25 * nhieu(H, W, 60, rs))                                 # chữ mòn không đều
    luu(a, 'chu-phim.png')


VIEC = dict(phim=chu_phim, ban=go_ban, oc=go_oc, san=go_san, phan=phan_canh, kich=kich_ban, the=the_mau, vuon=vuon, tham=tham, nhan=nhan)

if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True)
    for k in (sys.argv[2:] or VIEC):
        VIEC[k]()
