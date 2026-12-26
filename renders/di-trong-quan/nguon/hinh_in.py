# -*- coding: utf-8 -*-
"""Hình in trong cảnh: màn hình COCO, áp phích, tranh treo, bảng phân cảnh, màn dựng phim, bìa sách, biểu tượng máy quay.
Vẽ bằng mã, lấy logo COCO và khung hình ứng dụng có sẵn trong public/.   python hinh_in.py <thư mục ảnh bề mặt>"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); P = '/usr/share/fonts/opentype/inter/'
def f(t, c): return ImageFont.truetype(P + t + '.otf', int(round(c)))
def gian(d, x, y, chu, fo, mau, g):
    for c in chu: d.text((x, y), c, font=fo, fill=mau, anchor='ls'); x += fo.getlength(c) + g
    return x - g
def rong(chu, fo, g): return sum(fo.getlength(c) for c in chu) + g * (len(chu) - 1)
def giay(w, h, mau, hat=1.6, may=3., seed=1):
    """Nền giấy: hạt mịn và loang rất nhẹ."""
    r = np.random.default_rng(seed); a = np.zeros((h, w, 3), np.float32) + np.array(mau, np.float32); k = Image.fromarray((r.random((12, 12)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); a += ((np.asarray(k, np.float32) / 255 - .5) * 2 * may)[..., None] + r.normal(0, hat, (h, w, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def tivi():
    W, H = 1920, 1080; ic = Image.open(os.path.join(GOC, 'public', 'cocodrama', 'app-icon.png')).convert('RGB'); a = np.asarray(ic).astype(int); m = (a.max(2) - a.min(2)) > 60; ys, xs = np.where(m); x0, x1, y0, y1 = [int(v) for v in (np.percentile(xs, .3), np.percentile(xs, 99.7), np.percentile(ys, .3), np.percentile(ys, 99.7))]
    hh = int((x1 - x0) / 1.66); yc = int(y0 + (y1 - y0) * .505); k = ic.crop((x0 + 3, yc - hh // 2, x1 - 3, yc + hh // 2)); w = 1240; h = int(w * k.height / k.width); k = k.resize((w, h), Image.LANCZOS); im = Image.new('RGB', (W, H), (249, 249, 247)); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).rounded_rectangle([(W - w) // 2 + 6, (H - h) // 2 + 18, (W + w) // 2 - 6, (H + h) // 2 + 26], 150, fill=70); im.paste((150, 120, 100), (0, 0), b.filter(ImageFilter.GaussianBlur(26))); m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle([4, 4, w * 2 - 5, h * 2 - 5], 300, fill=255); im.paste(k, ((W - w) // 2, (H - h) // 2), m.resize((w, h), Image.LANCZOS)); return im
def ap_phich():
    W, H = 1300, 2100; im = giay(W, H, (25, 26, 27), 1.2, 1.5); d = ImageDraw.Draw(im); m = (226, 220, 206); fo = f('InterDisplay-Medium', 178); x = 220
    for i, c in enumerate(('FOCUS', 'COFFEE', 'CREATE')): gian(d, x, 590 + i * 236, c, fo, m, 13)
    d.line([(x + 4, 1210), (1056, 1210)], fill=(190, 184, 170), width=5); fo = f('Inter-Regular', 72)
    for i, c in enumerate(('GOOD COFFEE', 'GOOD PEOPLE', 'GOOD IDEAS')): gian(d, x + 4, 1410 + i * 134, c, fo, (186, 180, 167), 12)
    return im
def tranh():
    """Tranh trừu tượng khối bo như ảnh văn phòng: đỏ đất, lục thẫm, be, nâu cát; mép cọ và vân giấy."""
    W, H = 1500, 1800; im = giay(W, H, (228, 219, 201), 2.2, 5); r = np.random.default_rng(6)
    def mang(ve, mau, seed):
        m = Image.new('L', (W, H), 0); ve(ImageDraw.Draw(m)); a = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; q = np.random.default_rng(seed); n = np.asarray(Image.fromarray((q.random((H // 9, W // 9)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; a = np.clip((a + (n - .5) * .30 - .5) * 9 + .5, 0, 1); v = np.asarray(Image.fromarray((q.random((H // 4, 14)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; t = np.array(mau, np.float32) + ((v - .5) * 16 + (n - .5) * 10)[..., None]; b = np.asarray(im, np.float32); return Image.fromarray(np.clip(b * (1 - a[..., None]) + t * a[..., None], 0, 255).astype(np.uint8))
    im = mang(lambda d: d.polygon([(900, 130), (1400, 130), (1400, 1660), (1060, 1660), (860, 1240)], fill=255), (38, 54, 44), 1); im = mang(lambda d: (d.pieslice([-120, 900, 960, 2000], 180, 360, fill=255), d.rectangle([-10, 1440, 960, 1660], fill=255)), (186, 141, 84), 2); im = mang(lambda d: d.ellipse([260, 270, 940, 1010], fill=255), (176, 80, 40), 3); im = mang(lambda d: d.rounded_rectangle([880, 230, 1290, 800], 205, fill=255), (143, 145, 114), 4); im = mang(lambda d: d.ellipse([740, 820, 1390, 1560], fill=255), (24, 27, 27), 5); d = ImageDraw.Draw(im); d.line([(604, 276), (602, 1660)], fill=(34, 31, 28), width=11); return im
def nui():
    """Tranh ngang: núi và biển lúc hoàng hôn, vài lớp màu trầm in lụa."""
    W, H = 1700, 1080; im = giay(W, H, (214, 200, 176), 1.8, 4); a = np.asarray(im, np.float32).copy(); x = np.arange(W); y = np.arange(H)[:, None]; r = np.random.default_rng(4); s = np.clip((y - 40) / 620., 0, 1); a = a * (1 - .55 * s[..., None]) + np.array((196, 138, 96), np.float32) * (.55 * s[..., None]); q = np.hypot(x - 1180, y - 430); m = np.clip((118 - q) / 1.6, 0, 1)[..., None]; a = a * (1 - m) + np.array((206, 92, 52), np.float32) * m
    for k, (h0, bd, mau) in enumerate(((640, 170, (142, 128, 112)), (720, 190, (96, 104, 98)), (800, 150, (56, 74, 72)))):
        f = sum(np.sin(x / r.uniform(70, 420) + r.uniform(0, 6)) * r.uniform(.2, 1) for _ in range(6)) / 3; g = np.abs(np.sin(x / 520. + k * 1.9)) ** 1.6; e = h0 - bd * g - 26 * f; m = np.clip((y - e) / 1.8, 0, 1)[..., None]; a = a * (1 - m) + np.array(mau, np.float32) * m
    m = np.clip((y - 880) / 1.6, 0, 1)[..., None]; a = a * (1 - m) + np.array((46, 66, 74), np.float32) * m
    for i in range(46): yy = int(896 + r.uniform(0, 1) ** 1.3 * 176); x0 = int(r.uniform(0, W)); l = int(r.uniform(40, 260)); a[yy:yy + 2, x0:x0 + l] = a[yy:yy + 2, x0:x0 + l] * .6 + np.array((214, 170, 130), np.float32) * .4
    return Image.fromarray(np.clip(a + r.normal(0, 1.6, a.shape), 0, 255).astype(np.uint8))
def bang_phan_canh():
    """Bảng trắng phân cảnh vẽ tay bằng bút lông."""
    W, H = 2400, 1200; im = giay(W, H, (238, 238, 234), .8, 3); d = ImageDraw.Draw(im); r = np.random.default_rng(3); den, xanh, do = (44, 48, 54), (38, 70, 122), (186, 74, 40)
    def net(Q, c=den, w=6):
        Q = np.asarray(Q, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); n = max(3, int(L[-1] / 26)); s = np.linspace(0, L[-1], n); X = np.stack([np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])], 1) + r.normal(0, 1.3, (n, 2)); d.line([tuple(p) for p in X], fill=c, width=w, joint='curve')
    tron = lambda x, y, q, c=den: net([(x + q * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 6.4, 26)], c); hop_ = lambda x, y, w, h: net([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]); d.text((92, 128), 'Phân cảnh', font=f('Inter-SemiBoldItalic', 70), fill=xanh, anchor='ls'); d.text((92 + 420, 128), 'tập 01', font=f('Inter-Italic', 54), fill=do, anchor='ls')
    for j in range(2):
        for i in range(4):
            x, y, w, h = 92 + i * 572, 190 + j * 500, 500, 290; hop_(x, y, w, h); k = i + 4 * j
            if k == 0: net([(x, y + 190), (x + w, y + 165)]); tron(x + 350, y + 92, 42, do); net([(x + 60, y + 188), (x + 130, y + 120), (x + 200, y + 182)])
            if k in (1, 5): tron(x + 250, y + 98, 48); net([(x + 130, y + h), (x + 160, y + 190), (x + 250, y + 160), (x + 340, y + 190), (x + 370, y + h)])
            if k in (2, 6): net([(x, y + h), (x + 200, y + 130), (x + 300, y + 130), (x + w, y + h)]); net([(x + 200, y + 130), (x + 200, y)]); net([(x + 300, y + 130), (x + 300, y)]); tron(x + 250, y + 170, 16, do)
            if k in (3, 7):
                for q in (170, 330): tron(x + q, y + 110, 36); net([(x + q - 80, y + h), (x + q - 50, y + 180), (x + q, y + 160), (x + q + 50, y + 180), (x + q + 80, y + h)])
            if k == 4: net([(x + 40, y + 220), (x + 180, y + 90), (x + 300, y + 200), (x + 380, y + 130), (x + 470, y + 220)]); tron(x + 400, y + 70, 28, do)
            for q in range(2): net([(x, y + h + 54 + q * 42), (x + r.uniform(230, 460), y + h + 54 + q * 42)], (120, 126, 134), 5)
    return im
def man_dung_phim():
    """Màn hình dựng phim: khung xem, ô vật liệu, dải thời gian."""
    W, H = 1920, 1080; im = Image.new('RGB', (W, H), (24, 26, 28)); d = ImageDraw.Draw(im); r = np.random.default_rng(8); g = [Image.open(os.path.join(GOC, 'public', 'hy-garden', n)).convert('RGB') for n in ('front-yard.jpg', 'coffee-workspace.jpg', 'trieu-hy-office.jpg', 'upstairs-workspace.jpg')]
    d.rectangle([0, 0, W, 34], fill=(34, 36, 39)); d.rectangle([20, 54, 560, 640], fill=(31, 33, 36)); d.rectangle([580, 54, 1500, 640], fill=(12, 13, 14)); d.rectangle([1520, 54, 1900, 640], fill=(31, 33, 36))
    for i in range(8): c = g[i % 4]; k = c.resize((240, 150), Image.LANCZOS) if i < 4 else c.crop((300, 200, 1100, 700)).resize((240, 150), Image.LANCZOS); im.paste(k, (36 + (i % 2) * 262, 72 + (i // 2) * 140)) if (i // 2) < 4 else None
    k = g[0].crop((0, 136, 1448, 950)).resize((896, 504), Image.LANCZOS); im.paste(k, (592, 78))
    for i in range(12): y = 90 + i * 44; d.rectangle([1544, y, 1544 + 60 + int(r.integers(10, 90)), y + 9], fill=(110, 114, 118)); d.rectangle([1720, y, 1876, y + 9], fill=(52, 55, 59)); d.rectangle([1720, y, 1720 + int(r.integers(30, 150)), y + 9], fill=(120, 132, 128))
    m = ((92, 128, 86), (176, 88, 52), (88, 92, 142), (70, 106, 148), (150, 138, 78))
    for t in range(5):
        y = 700 + t * 70; d.rectangle([20, y, 110, y + 56], fill=(40, 43, 46)); x = 124
        while x < 1890: w = int(r.integers(60, 300)); w = min(w, 1896 - x); c = m[t] if r.random() > .16 else (30, 32, 34); d.rectangle([x, y, x + w - 5, y + 56], fill=c); [d.line([(q, y + 28 - (h := int(r.integers(2, 22)))), (q, y + 28 + h)], fill=tuple(int(v * .6) for v in c), width=2) for q in range(x + 4, x + w - 8, 5)] if t >= 2 and c == m[t] else None; x += w
    d.line([(1010, 676), (1010, 1060)], fill=(232, 220, 196), width=4); return im
def bia_sach():
    """Bảng 4 bìa sách (2x2), mỗi bìa 600x840."""
    im = Image.new('RGB', (1200, 1680)); L = (((58, 66, 60), (222, 212, 188)), ((214, 203, 178), (168, 62, 44)), ((150, 84, 48), (236, 224, 200)), ((36, 44, 58), (206, 186, 142)))
    for i, (n, m) in enumerate(L):
        b = giay(600, 840, n, 1.8, 3, i + 2); d = ImageDraw.Draw(b)
        if i == 0: d.rectangle([44, 44, 556, 796], outline=m, width=5); gian(d, 300 - rong('KHUNG HÌNH', f('InterDisplay-Medium', 62), 6) / 2, 420, 'KHUNG HÌNH', f('InterDisplay-Medium', 62), m, 6); d.line([(240, 470), (360, 470)], fill=m, width=4)
        if i == 1: d.ellipse([170, 210, 430, 470], fill=m); d.text((300, 640), 'Ánh sáng', font=f('InterDisplay-SemiBold', 72), fill=(60, 48, 40), anchor='ms'); d.text((300, 700), 'và bóng tối', font=f('Inter-Regular', 40), fill=(60, 48, 40), anchor='ms')
        if i == 2: [d.line([(70, 120 + k * 22), (530, 120 + k * 22)], fill=m, width=3) for k in range(12)]; d.text((70, 560), 'Cà phê', font=f('InterDisplay-Bold', 88), fill=m, anchor='ls'); d.text((70, 640), 'mỗi ngày', font=f('InterDisplay-Light', 72), fill=m, anchor='ls')
        if i == 3: d.polygon([(300, 180), (470, 480), (130, 480)], outline=m, width=6); d.text((300, 660), 'CHUYỆN PHIM', font=f('InterDisplay-SemiBold', 62), fill=m, anchor='ms')
        im.paste(b, ((i % 2) * 600, (i // 2) * 840))
    return im
def vanh_logo():
    """Vành logo: cam bên trái, vàng rêu ở trên, xanh ngọc bên phải và dưới (UV -1..1 đổi về 0..1)."""
    n = 512; y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]; a = np.degrees(np.arctan2(y, x)) % 360; a = np.where(a > 240, a - 360, a); M = [(-90, (58, 158, 152)), (0, (92, 170, 150)), (35, (142, 172, 110)), (62, (206, 168, 84)), (100, (240, 146, 70)), (200, (234, 112, 62))]; q = [v for v, _ in M]; return Image.fromarray(np.stack([np.interp(a, q, [c[i] for _, c in M]) for i in range(3)], -1).astype(np.uint8))
TEP = {'in-tivi': tivi, 'in-ap-phich': ap_phich, 'in-tranh': tranh, 'in-bang': bang_phan_canh, 'in-nui': nui, 'in-dung-phim': man_dung_phim, 'in-bia': bia_sach, 'in-vanh': vanh_logo}
if __name__ == '__main__':
    ra = sys.argv[1]; os.makedirs(ra, exist_ok=True)
    for t in sys.argv[2:] or TEP: TEP[t]().save(os.path.join(ra, t + '.png')); print(t, flush=True)
