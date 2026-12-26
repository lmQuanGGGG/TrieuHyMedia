# -*- coding: utf-8 -*-
"""Vẽ hoạ tiết bằng numpy: sàn bê tông mài phủ trọn phòng, tường gạch sơn xám than, trang giấy, thẻ, sổ.
  python hoa_tiet.py <thư-mục-ảnh>       (mặc định lấy biến môi trường TEX)
Mọi ảnh tự sinh từ số ngẫu nhiên cố định, không dùng ảnh ngoài."""
import sys, os, math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

RA = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else os.environ.get('TEX', '/tmp/tex')


def lin(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def ma(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def luu(ten, a, goc='mau'):
    """a: tuyến tính nếu goc='mau', nguyên giá trị nếu 'so'."""
    a = np.asarray(a, np.float32)
    v = ma(a) if goc == 'mau' else np.clip(a, 0, 1)
    v = (v * 255 + np.random.RandomState(0).rand(*v.shape[:2])[(...,) + (None,) * (v.ndim - 2)] - .5).round().clip(0, 255).astype(np.uint8)
    p = os.path.join(RA, ten)
    Image.fromarray(v).save(p + '.tam', 'PNG', compress_level=1)
    os.replace(p + '.tam', p)
    print(ten, v.shape, flush=True)


def luu16(ten, a):
    """Ảnh cao độ 16 bit một kênh."""
    import cv2
    p = os.path.join(RA, ten)
    cv2.imwrite(p + '.tam.png', (np.clip(a, 0, 1) * 65535).round().astype(np.uint16))
    os.replace(p + '.tam.png', p)
    print(ten, a.shape, '16 bit', flush=True)


def pha(h, w, co, rs, vong=False, bac=4, giam=.5):
    """Nhiễu mượt nhiều tầng 0..1; co: cỡ hạt lớn nhất tính bằng điểm ảnh. vong=True thì lặp liền mép."""
    r = np.zeros((h, w), np.float32)
    A = 1.
    tong = 0
    for b in range(bac):
        c = max(2., co / 2 ** b)
        nh, nw = max(2, int(round(h / c))), max(2, int(round(w / c)))
        g = rs.rand(nh, nw).astype(np.float32)
        if vong:
            g = np.pad(g, 3, 'wrap')
            z = ndi.zoom(g, (h / nh, w / nw), order=3, mode='nearest', grid_mode=True)
            oy, ox = int(round(3 * h / nh)), int(round(3 * w / nw))
            z = z[oy:oy + h, ox:ox + w]
        else:
            g = np.pad(g, 3, 'reflect')
            z = ndi.zoom(g, (h / nh, w / nw), order=3, mode='nearest', grid_mode=True)
            oy, ox = int(round(3 * h / nh)), int(round(3 * w / nw))
            z = z[oy:oy + h, ox:ox + w]
        r += A * z
        tong += A
        A *= giam
    r /= tong
    return (r - r.min()) / (r.max() - r.min())


def buoc(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ sàn: X -5..5, Y -8..4, 2,5 mm mỗi điểm
def san():
    import cv2
    rs = np.random.RandomState(11)
    m = .0025
    W, H = int(10 / m), int(12 / m)
    px = lambda x, y: (int(round((x + 5) / m)), int(round((4 - y) / m)))           # hàng 0 là Y=4
    to = pha(H, W, 900, rs, bac=5, giam=.55)
    vua = pha(H, W, 160, rs, bac=5, giam=.62)
    nho = pha(H, W, 18, rs, bac=3, giam=.7)
    hat = rs.rand(H, W).astype(np.float32)
    cat = ndi.gaussian_filter(hat, .8)
    cat = (cat - cat.mean()) / cat.std()
    # vệt bay xoa: nhiều cung tròn mờ
    bay = np.zeros((H, W), np.float32)
    for i in range(900):
        x, y = rs.randint(0, W), rs.randint(0, H)
        r = rs.randint(120, 420)
        a = rs.uniform(0, 360)
        cv2.ellipse(bay, (x, y), (r, int(r * rs.uniform(.82, 1))), a, 0, rs.uniform(25, 85), float(rs.uniform(-1, 1)), int(rs.randint(1, 5)), cv2.LINE_AA)
    bay = ndi.gaussian_filter(bay, 1.4)
    # xước: kéo chân đèn, thùng
    xuoc = np.zeros((H, W), np.float32)
    for i in range(420):
        x, y = rs.randint(0, W), rs.randint(0, H)
        a = rs.uniform(0, math.pi)
        L = rs.exponential(90) + 20
        P = []
        for k in range(12):
            P.append((int(x), int(y)))
            a += rs.normal(0, .05)
            x += math.cos(a) * L / 12
            y += math.sin(a) * L / 12
        cv2.polylines(xuoc, [np.array(P, np.int32)], False, float(rs.uniform(.25, 1)), 1, cv2.LINE_AA)
    xuoc = ndi.gaussian_filter(xuoc, .5)
    # vệt cao su đen: cung ngắn mềm
    den = np.zeros((H, W), np.float32)
    for i in range(130):
        x, y = rs.randint(0, W), rs.randint(int(H * .15), H)
        a = rs.uniform(0, math.pi)
        L = rs.uniform(30, 180)
        c = rs.normal(0, .12)
        P = []
        for k in range(14):
            P.append((int(x), int(y)))
            a += c / 3
            x += math.cos(a) * L / 14
            y += math.sin(a) * L / 14
        t = np.zeros((1, 1))
        cv2.polylines(den, [np.array(P, np.int32)], False, float(rs.uniform(.2, .8)), int(rs.randint(2, 7)), cv2.LINE_AA)
    den = ndi.gaussian_filter(den, 1.6) * (.4 + .9 * nho)
    # vết loang nước, dầu cũ: viền đậm hơn lòng
    loang = np.zeros((H, W), np.float32)
    vien = np.zeros((H, W), np.float32)
    for i in range(46):
        x, y, r = rs.randint(0, W), rs.randint(0, H), rs.uniform(18, 110)
        y0, y1, x0, x1 = max(0, int(y - 2 * r)), min(H, int(y + 2 * r)), max(0, int(x - 2 * r)), min(W, int(x + 2 * r))
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.hypot((xx - x) * rs.uniform(.7, 1.3), yy - y) / r + (vua[y0:y1, x0:x1] - .5) * 1.5
        k = rs.uniform(.3, 1)
        loang[y0:y1, x0:x1] += k * (1 - buoc(d, .80, 1.0))
        vien[y0:y1, x0:x1] += k * np.exp(-((d - .92) / .05) ** 2)
    # rạn chân chim: đi ngẫu nhiên
    nut = np.zeros((H, W), np.float32)
    for x, y, a, L in ((-4.2, -1.4, .5, 3.4), (1.9, -4.9, 2.2, 2.6), (3.2, 1.6, -1.2, 2.2), (-1.8, -6.2, .2, 3.0), (-3.4, 3.2, -.7, 1.8)):
        X, Y = px(x, y)
        P = []
        for k in range(int(L / .02)):
            P.append((int(X), int(Y)))
            a += rs.normal(0, .22) - .02 * a
            X += math.cos(a) * .02 / m
            Y -= math.sin(a) * .02 / m
        cv2.polylines(nut, [np.array(P, np.int32)], False, 1., 1, cv2.LINE_AA)
    nut = ndi.gaussian_filter(nut, .55)
    # mạch cắt co giãn 3 m một đường
    mach = np.zeros((H, W), np.float32)
    for x in (-2.6, .9, 4.4):
        X, _ = px(x, 0)
        mach[:, X:X + 2] = 1
    for y in (-6.1, -2.95, .2, 3.35):
        _, Y = px(0, y)
        mach[Y:Y + 2, :] = 1
    me_m = ndi.gaussian_filter(mach, 3.5) * (nho > .62)                    # sứt mép mạch
    # lối đi mòn sáng và bóng hơn: từ cửa kho tới phông
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    Xm, Ym = xx * m - 5, 4 - yy * m
    loi = np.exp(-((Xm - .3 - .35 * np.sin(Ym * .7)) / 1.25) ** 2) * buoc(Ym, 2.0, -.5)
    v = .56 + .30 * (to - .5) + .34 * (vua - .5) + .16 * (nho - .5) + .028 * cat + .030 * bay
    v += .05 * loi - .13 * np.clip(loang, 0, 1.2) - .10 * np.clip(vien, 0, 1.2) + .10 * xuoc - .30 * np.clip(den, 0, 1)
    v = np.clip(v, .05, 1.1)
    a, b, c = lin('#3E3D3B'), lin('#77746E'), lin('#A19C92')
    t = v[..., None]
    M = np.where(t < .6, a + (b - a) * (t / .6), b + (c - b) * ((t - .6) / .5))
    am = (pha(H, W, 420, rs, bac=3) - .5)[..., None]                       # ngả ấm, ngả lạnh theo mảng
    M = M * (1 + am * np.array([.10, .01, -.10]))
    soi = (cat > 2.5) | (cat < -2.8)
    soi = ndi.gaussian_filter(soi.astype(np.float32), .7)[..., None]
    M = M * (1 - .22 * soi)
    M = M * (1 - .62 * np.clip(nut, 0, 1)[..., None]) * (1 - .80 * mach[..., None]) * (1 - .25 * np.clip(me_m * 3, 0, 1)[..., None])
    luu('san-mau.png', M)
    # độ nhám: chỗ mài kỹ bóng hơn, vết dầu bóng, xước và sứt nhám
    n = .37 + .17 * (vua - .5) + .22 * (to - .5) + .07 * (nho - .5) - .06 * loi + .16 * xuoc + .28 * np.clip(den, 0, 1) - .07 * np.clip(loang, 0, 1) + .03 * bay
    n = np.clip(n + .35 * mach + .2 * np.clip(me_m * 3, 0, 1), .20, .85)
    # cao độ: lượn rất nhẹ, mạch sâu
    h = .72 + .10 * (vua - .5) + .06 * (nho - .5) + .012 * cat + .02 * bay - .10 * xuoc - .45 * np.clip(nut, 0, 1) - .62 * mach - .30 * np.clip(me_m * 3, 0, 1)
    luu('san-nham.png', n, 'so')
    luu16('san-cao.png', h)


# ------------------------------------------------------------------ tường gạch: ô 2,76 x 2,70 m, 1 mm mỗi điểm, lặp liền mép
def gach():
    rs = np.random.RandomState(5)
    bw, bh, mv = 230, 75, 10
    nc, nr = 12, 36
    W, H = bw * nc, bh * nr
    nho = pha(H, W, 14, rs, True, 3, .7)
    vua = pha(H, W, 90, rs, True, 4, .6)
    to = pha(H, W, 700, rs, True, 4, .55)
    ria = pha(H, W, 30, rs, True, 3, .6)
    cao = np.zeros((H, W), np.float32)
    sac = np.zeros((H, W), np.float32)
    trong = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    hang = yy // bh
    le = (hang % 2) * (bw // 2)
    lech_h = rs.randint(-5, 6, nr)[hang]                                     # thợ xây tay: mạch đứng không thẳng tắp
    X = (xx + le + lech_h) % W
    cot = X // bw
    u, v = X % bw, yy % bh
    dg = rs.randint(-3, 4, (nr, nc))[hang, cot]                             # viên dài ngắn khác nhau
    dv = rs.randint(-2, 3, (nr, nc))[hang, cot]
    du = np.minimum(u - mv / 2, bw - mv / 2 + dg * .5 - u)
    dw = np.minimum(v - mv / 2 + dv * .5, bh - mv / 2 - v)
    d = np.minimum(du, dw) + (ria - .5) * 7                                  # khoảng cách tới mép viên, mép không đều
    goc = np.where((du < 12) & (dw < 12), np.hypot(np.clip(12 - du, 0, 12), np.clip(12 - dw, 0, 12)) - 12, 0)
    d = d - np.clip(goc, 0, 9)
    trong = buoc(d, -1.0, 5.0)
    r1 = rs.rand(nr, nc)[hang, cot].astype(np.float32)
    r2 = rs.normal(0, 1, (nr, nc))[hang, cot].astype(np.float32)
    r3 = rs.normal(0, 1, (nr, nc))[hang, cot].astype(np.float32)
    nghieng = r2 * (u / bw - .5) * .10 + r3 * (v / bh - .5) * .10
    ro = (nho < .24) * buoc(ria, .35, .6)                                    # rỗ mặt
    cao = .30 + trong * (.46 + .16 * r1 + nghieng) + .10 * (nho - .5) + .10 * (vua - .5) - .16 * ro * trong
    vua_tran = buoc(pha(H, W, 40, rs, True, 3, .6), .62, .78) * (1 - trong)     # vữa trào
    cao += .22 * vua_tran
    cao = ndi.gaussian_filter(cao, .9, mode='wrap')
    luu16('gach-cao.png', np.clip(cao, 0, 1))
    sac = .5 + .30 * (r1 - .5) + .35 * (to - .5) + .25 * (vua - .5) + .16 * (nho - .5) - .20 * (1 - trong)
    # sơn chảy, bụi bám trên gờ, chỗ bong lộ lớp sơn cũ
    bong = buoc(pha(H, W, 60, rs, True, 5, .72) + .10 * (r1 - .5), .735, .765) * trong
    bui = buoc(ndi.sobel(cao, 0, mode='wrap'), .06, .5) * .35
    a, b, c = lin('#2A2B2D'), lin('#4A4C4F'), lin('#6A6B6C')
    t = np.clip(sac, 0, 1)[..., None]
    M = np.where(t < .55, a + (b - a) * t / .55, b + (c - b) * (t - .55) / .45)
    M = M * (1 - bui[..., None]) + lin('#8B8880') * bui[..., None]
    cu = np.where(nho[..., None] > .45, lin('#8C7A6C'), lin('#7A4B3A'))
    M = M * (1 - .75 * bong[..., None]) + cu * .75 * bong[..., None]
    luu('gach-mau.png', M)
    luu('gach-nham.png', np.clip(.60 + .22 * (vua - .5) + .25 * bong + .12 * (1 - trong) - .10 * (to - .5), 0, 1), 'so')


# ------------------------------------------------------------------ giấy tờ (nét chữ chỉ là dòng kẻ, không đọc được)
def dong_chu(d, x0, y0, x1, buoc_y, so, rs, mau, day=2, le=.0):
    y = y0
    for i in range(so):
        x = x0
        het = x1 - (rs.uniform(.05, .45) * (x1 - x0) if i % 5 == 4 else rs.uniform(0, .08) * (x1 - x0))
        while x < het:
            L = rs.uniform(10, 42)
            d.line([(x, y + rs.uniform(-1, 1)), (min(x + L, het), y + rs.uniform(-1, 1))], fill=mau, width=day)
            x += L + rs.uniform(6, 10)
        y += buoc_y


def trang_giay():
    import cv2
    rs = np.random.RandomState(3)
    def nen(w, h, mau='#F1ECDF'):
        g = pha(h, w, 60, rs, bac=3)
        a = lin(mau)[None, None] * (.93 + .09 * g[..., None])
        return Image.fromarray((ma(a) * 255).astype(np.uint8))
    # sổ tay mở: hai trang, mực xanh, một trang phác khuôn hình
    im = nen(1200, 840)
    d = ImageDraw.Draw(im)
    for y in range(90, 800, 34):
        d.line([(30, y), (1170, y)], fill=(205, 205, 196), width=1)
    dong_chu(d, 60, 78, 560, 34, 20, rs, (38, 52, 78), 3)
    for k in range(3):
        y0 = 80 + k * 230
        d.rectangle([660, y0, 1010, y0 + 190], outline=(54, 56, 60), width=4)
        P = [(660 + 35 * i, y0 + 190 - 40 - 50 * abs(math.sin(i * .9 + k))) for i in range(11)]
        d.line(P, fill=(70, 72, 76), width=3)
        d.ellipse([780 + 60 * k, y0 + 50, 840 + 60 * k, y0 + 110], outline=(70, 72, 76), width=3)
        d.line([(1035, y0 + 40), (1130, y0 + 40)], fill=(38, 52, 78), width=3)
        d.line([(1035, y0 + 74), (1110, y0 + 74)], fill=(178, 63, 53), width=3)
    im.save(os.path.join(RA, 'so-tay.png'))
    # sổ cảnh: lưới khuôn hình và cột ghi chú
    im = nen(900, 1270)
    d = ImageDraw.Draw(im)
    d.rectangle([60, 60, 840, 130], fill=(18, 58, 50))
    for k in range(5):
        y0 = 170 + k * 212
        d.rectangle([60, y0, 390, y0 + 186], outline=(50, 50, 52), width=4)
        g = rs.randint(150, 215)
        d.rectangle([64, y0 + 4, 386, y0 + 182], fill=(g, g, g - 6))
        d.polygon([(64, y0 + 182), (150 + 20 * k, y0 + 90), (260, y0 + 130), (386, y0 + 70 + 12 * k), (386, y0 + 182)], fill=(g - 62, g - 60, g - 62))
        dong_chu(d, 430, y0 + 20, 830, 30, 5, rs, (62, 62, 64), 4)
    im.save(os.path.join(RA, 'so-canh.png'))
    # bản kê dán tường
    im = nen(620, 877, '#ECE7DA')
    d = ImageDraw.Draw(im)
    dong_chu(d, 60, 70, 420, 34, 2, rs, (40, 40, 42), 9)
    dong_chu(d, 60, 170, 560, 30, 21, rs, (84, 84, 86), 4)
    im.save(os.path.join(RA, 'ban-ke.png'))
    print('giấy xong', flush=True)


if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True)
    viec = sys.argv[2:] or ['san', 'gach', 'trang_giay']
    for v in viec:
        globals()[v]()
