# -*- coding: utf-8 -*-
"""Vẽ mọi hoạ tiết bằng numpy/PIL: gỗ óc chó, thang số khắc, tờ phân cảnh, tấm phông văn phòng.

Chạy: python hoa_tiet.py [ten ...]   (không tham số = vẽ hết). Tệp ra nằm ở thư mục tạm MQ_TAM.
"""
import glob
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHO = os.path.dirname(os.path.dirname(GOC))
TAM = os.environ.get("MQ_TAM", os.path.join(GOC, "tam"))
os.makedirs(TAM, exist_ok=True)
PHONG_CHU = os.environ.get("MQ_CHU", "/tmp")        # nơi có Barlow (OFL) đã giải nén từ gói npm @fontsource


def chu(co, dam=500, hep=True):
    ten = f"barlow{'-semi-condensed' if hep else ''}-latin-{dam}-normal"
    ttf = os.path.join(TAM, ten + ".ttf")
    if not os.path.exists(ttf):
        from fontTools.ttLib import TTFont
        nguon = glob.glob(os.path.join(PHONG_CHU, "**", ten + ".woff2"), recursive=True)[0]
        f = TTFont(nguon); f.flavor = None; f.save(ttf)
    return ImageFont.truetype(ttf, co)


def on(rng, h, w, oy, ox, bac=1):
    """Nhiễu mượt: ô (oy, ox) pixel, cộng dồn nhiều bậc."""
    ra = np.zeros((h, w), np.float32); bien = 1.0; tong = 0
    for _ in range(bac):
        gy, gx = int(math.ceil(h / oy)) + 3, int(math.ceil(w / ox)) + 3
        g = rng.standard_normal((gy, gx)).astype(np.float32)
        H2, W2 = max(h, int(round(gy * oy))), max(w, int(round(gx * ox)))
        if H2 * W2 > 3 * h * w + 4e6:                     # ô rất to: chỉ nội suy phần cần dùng
            my, mx = np.meshgrid(np.arange(h, dtype=np.float32) / oy + 1, np.arange(w, dtype=np.float32) / ox + 1, indexing="ij")
            z = cv2.remap(g, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        else:
            z = cv2.resize(g, (W2, H2), interpolation=cv2.INTER_CUBIC)
        ra += bien * z[:h, :w]; tong += bien ** 2
        bien *= 0.5; oy, ox = max(oy / 2, 1), max(ox / 2, 1)
    return ra / math.sqrt(tong) / 0.62


def buoc(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def luu(ten, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TAM, ten))
    print("->", ten, a.shape, flush=True)


# ------------------------------------------------------------------ gỗ óc chó
def go(ten="go", rong=1240, dai=2300, mm=0.32, hat=7, van_dai=9):
    """Mặt bàn óc chó ghép từ nhiều thanh; thớ chạy dọc trục dài (hàng = dọc bàn)."""
    rng = np.random.default_rng(hat)
    W, H = int(rong / mm), int(dai / mm)
    mau = np.zeros((H, W, 3), np.float32); cao = np.zeros((H, W), np.float32); nham = np.zeros((H, W), np.float32)
    canh = [0]
    while canh[-1] < W:
        canh.append(canh[-1] + int(rng.uniform(118, 176) / mm))
    canh[-1] = W
    if canh[-1] - canh[-2] < 60 / mm:
        canh.pop(-2)
    # màu óc chó thật: nâu sô-cô-la, phớt tím xám ở vệt sẫm
    A = np.array([0.415, 0.285, 0.195]); B = np.array([0.235, 0.150, 0.102]); C = np.array([0.555, 0.405, 0.290])
    for a, b in zip(canh[:-1], canh[1:]):
        w = b - a
        x = (np.arange(w) * mm)[None, :].astype(np.float32)
        y = (np.arange(H) * mm)[:, None].astype(np.float32)
        tam_x = rng.uniform(0.05, 0.95) * w * mm
        sau0 = rng.uniform(14, 52); thon = rng.uniform(0.012, 0.034) * rng.choice([-1, 1])
        cong = on(rng, H, w, 900 / mm, 400 / mm, 2) * 9
        song = on(rng, H, w, 260 / mm, 60 / mm, 3) * 3.0
        nho = on(rng, H, w, 60 / mm, 7 / mm, 2) * 0.35
        sau = sau0 + thon * (y - dai * rng.uniform(0.2, 0.8)) + on(rng, H, w, 700 / mm, 900 / mm, 1) * 7
        r = np.sqrt((x - tam_x + cong) ** 2 + sau ** 2) + song + nho
        rv = rng.uniform(3.2, 5.6)
        bang = np.interp(np.linspace(0, 1, 4096), np.linspace(0, 1, 90), np.cumsum(rng.uniform(0.55, 1.6, 90)))
        t = np.interp(r / 420.0, np.linspace(0, 1, 4096), bang) * (90 / 420 * rv / 1.0) * (5.0 / rv) ** 0.4
        fr = t - np.floor(t)
        idx = np.floor(t).astype(int)
        dam = rng.uniform(0.35, 1.0, 4000)[idx % 4000].astype(np.float32)
        muon = np.exp(-((1 - fr) / 0.13) ** 1.2) + 0.55 * fr ** 3 + 0.5 * np.exp(-(fr / 0.05) ** 1.3)
        soc = on(rng, H, w, 1400 / mm, 22 / mm, 3)                          # vệt màu rộng dọc thớ
        soi = on(rng, H, w, 55 / mm, 0.9 / mm, 2)                           # sợi gỗ mảnh
        k = 0.42 + 0.15 * soc + 0.050 * soi + 0.60 * muon * dam
        sang = buoc(-soc - 0.35 * muon + 0.3 * on(rng, H, w, 500 / mm, 30 / mm, 2), 0.7, 2.2)
        c = A + (B - A) * np.clip(k, 0, 1.25)[..., None]
        c = c + (C - c) * (0.45 * sang)[..., None]
        # lỗ mạch: gạch ngắn sẫm dọc thớ, dày hơn ở gỗ sớm
        lo = on(rng, H, w, 4.4 / mm, 0.33 / mm, 1)
        ng = 1.72 - 0.55 * np.exp(-((fr - 0.12) / 0.22) ** 2) + 0.25 * on(rng, H, w, 40 / mm, 12 / mm, 1)
        lo = buoc(lo, ng, ng + 0.55)
        c = c * (1 - 0.36 * lo)[..., None]
        tia = on(rng, H, w, 1.6 / mm, 0.6 / mm, 1)
        c = c * (1 + 0.018 * tia)[..., None]
        c = c * rng.uniform(0.90, 1.08) * (1 + 0.03 * on(rng, H, w, 900 / mm, 300 / mm, 1))[..., None]
        if rng.random() < 0.5:                                              # thanh ghép lật đầu đuôi
            c, lo, muon = c[::-1], lo[::-1], muon[::-1]
        mau[:, a:b] = c
        cao[:, a:b] = 1 - 0.75 * lo - 0.10 * np.clip(muon, 0, 1)
        nham[:, a:b] = 0.36 + 0.22 * lo + 0.05 * np.clip(muon, 0, 1) + 0.02 * soi
        mau[:, max(a - 1, 0):a + 1] *= 0.72                                 # mạch ghép mảnh như sợi tóc
        cao[:, max(a - 1, 0):a + 1] -= 0.35
    # hao mòn nhẹ: vệt lau, xước tóc, vài chấm lõm
    lau = on(rng, H, W, 180 / mm, 260 / mm, 3)
    nham += 0.030 * lau
    xuoc = Image.new("L", (W, H), 0); d = ImageDraw.Draw(xuoc)
    for _ in range(420):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H); q = rng.normal(math.pi / 2, 0.9); L = rng.gamma(2.2, 14) / mm
        cx, cy = x0 + math.cos(q) * L, y0 + math.sin(q) * L
        mx, my = (x0 + cx) / 2 + rng.normal(0, L * 0.05), (y0 + cy) / 2 + rng.normal(0, L * 0.05)
        d.line([(x0, y0), (mx, my), (cx, cy)], fill=int(rng.uniform(40, 150)), width=1)
    xuoc = np.asarray(xuoc, np.float32) / 255
    nham += 0.16 * xuoc; cao -= 0.10 * xuoc
    luu(ten + "_mau.png", mau)
    luu(ten + "_phu.png", np.dstack([np.clip(nham, 0, 1), np.clip(cao, 0, 1), np.zeros_like(cao)]))


# ------------------------------------------------------------------ thang số khắc
def ke_vach(d, x, y0, y1, day, mau):
    d.rectangle([x - day / 2, y0, x + day / 2, y1], fill=mau)


def thang(ten, W, H, ve):
    im = Image.new("RGB", (W, H), (0, 0, 0)); ve(im, ImageDraw.Draw(im)); im.save(os.path.join(TAM, ten)); print("->", ten, im.size, flush=True)


TRANG, CAM = (255, 0, 0), (0, 255, 0)          # kênh R = khắc sơn trắng, G = khắc sơn cam


def so(im, d, x, y, s, co, mau, dam=500, neo="l", hep=True):
    """Số đứng khi nhìn từ hông trái máy (ống kính chĩa sang trái), như ống kính phim. neo l: chữ bắt đầu ở y; r: kết thúc ở y."""
    f = chu(co, dam, hep); w = int(f.getlength(s)) + 8; h = int(co * 1.5)
    o = Image.new("L", (w, h), 0); ImageDraw.Draw(o).text((4, h / 2), s, font=f, fill=255, anchor="lm")
    o = o.rotate(-90, expand=True)
    dy = {"l": 0, "r": -o.height, "m": -o.height / 2}[neo]
    im.paste(Image.new("RGB", o.size, mau), (int(x - o.width / 2 + co * 0.02), int(y + dy)), o)


def vo_cuc(d, x, y, P, mau):
    q = np.linspace(0, 2 * math.pi, 90)
    a = 2.3 * P; m = 1 + np.sin(q) ** 2
    d.line([(x + 1.5 * a * np.sin(t) * np.cos(t) / k, y + a + a * np.cos(t) / k) for t, k in zip(q, m)], fill=mau, width=int(0.42 * P), joint="curve")


def thang_net():
    """Vòng lấy nét: chu vi ~ 333 mm × 24 mm, 30 px/mm. Mét màu trắng, feet màu cam."""
    P = 30; W, H = int(333 * P), int(24 * P)

    def goc(m):                                  # quãng xoay ~ 300 độ, nén dần về vô cực
        t = (1 / 0.45 - 1 / m) / (1 / 0.45) if m < 1e6 else 1.0
        return 0.07 + 0.80 * t ** 1.55

    def ve(im, d):
        for m, s in [(0.45, "0.45"), (0.5, "0.5"), (0.55, ".55"), (0.6, "0.6"), (0.7, "0.7"), (0.8, "0.8"), (0.9, "0.9"), (1, "1"), (1.2, "1.2"),
                     (1.5, "1.5"), (2, "2"), (3, "3"), (5, "5"), (10, "10"), (1e9, "∞")]:
            x = goc(m) * W
            ke_vach(d, x, 0, 4.2 * P, 0.30 * P, TRANG)
            if s == "∞":
                vo_cuc(d, x, 5.4 * P, P, TRANG)
            else:
                so(im, d, x, 5.0 * P, s, int(4.5 * P), TRANG)
        ms = [0.45 + 0.01 * i for i in range(15)] + [0.6 + 0.02 * i for i in range(20)] + [1 + 0.1 * i for i in range(10)] + [2 + 0.25 * i for i in range(4)] + [3, 3.5, 4, 5, 6, 8, 10, 15, 25]
        for m in ms:
            ke_vach(d, goc(m) * W, 0, 2.0 * P, 0.18 * P, TRANG)
        for ft, s in [(1.5, "1.6"), (1.75, "1.9"), (2, "2"), (2.25, "2.3"), (2.5, "2.6"), (3, "3"), (3.5, "3.6"), (4, "4"), (5, "5"), (7, "7"), (10, "10"), (15, "15"), (30, "30"), (1e9, "∞")]:
            x = goc(ft * 0.3048) * W + 0.0 * P
            ke_vach(d, x, H - 4.2 * P, H, 0.30 * P, CAM)
            if s == "∞":
                vo_cuc(d, x, H - 10.0 * P, P, CAM)
            else:
                so(im, d, x, H - 5.0 * P, s, int(4.3 * P), CAM, neo="r")
        for i in range(60):
            ft = 1.5 + i * 0.0833 * (1 + i / 25)
            ke_vach(d, goc(ft * 0.3048) * W, H - 2.0 * P, H, 0.18 * P, CAM)
    thang("thang_net.png", W, H, ve)


def thang_khau():
    """Vòng khẩu độ: chu vi ~ 306 mm × 14 mm, 30 px/mm."""
    P = 30; W, H = int(306 * P), int(14 * P)

    def ve(im, d):
        for dau, mau in ((0.06, TRANG), (0.56, CAM)):
            for i, s in enumerate(["1.5", "2", "2.8", "4", "5.6", "8", "11", "16", "22"]):
                x = (dau + 0.040 * i + (0.0 if i else 0.006)) * W
                ke_vach(d, x, H - 4.0 * P, H, 0.30 * P, mau)
                so(im, d, x, H - 4.9 * P, s, int(5.0 * P), mau, neo="r")
                if i < 8:
                    for k in (1, 2):
                        ke_vach(d, x + k / 3 * 0.040 * W, H - 2.2 * P, H, 0.18 * P, mau)
    thang("thang_khau.png", W, H, ve)


def vach_chuan():
    """Vòng cố định giữa hai thang: vạch chuẩn trắng, cặp số độ sâu nét."""
    P = 30; W, H = int(318 * P), int(9 * P)

    def ve(im, d):
        for g, mau in ((0.22, TRANG), (0.72, CAM)):
            x = g * W
            ke_vach(d, x, 0, H, 0.45 * P, TRANG)
            for i, s in enumerate(["4", "8", "16", "22"]):
                dx = (4.2 + 5.2 * i) * P
                for sg in (-1, 1):
                    ke_vach(d, x + sg * dx, 0, 2.4 * P, 0.2 * P, mau)
                    so(im, d, x + sg * dx, 3.1 * P, s, int(3.1 * P), mau)
    thang("vach_chuan.png", W, H, ve)


def mat_truoc():
    """Mặt trước vòng đầu: số viết theo cung, 2048² phủ 116 mm."""
    S = 4096; mmp = S / 116.0

    def ve(im, d):
        def cung(s, r, g0, co, mau, dam=500, gian=1.0):
            f = chu(int(co * mmp), dam, False)
            w = [f.getlength(c) + gian * mmp * 0.35 for c in s]
            tong = sum(w); g = g0 - tong / 2 / (r * mmp)
            for c, wi in zip(s, w):
                gg = g + wi / 2 / (r * mmp); g += wi / (r * mmp)
                o = Image.new("L", (int(co * mmp * 2), int(co * mmp * 2)), 0)
                ImageDraw.Draw(o).text((o.width / 2, o.height / 2), c, font=f, fill=255, anchor="mm")
                o = o.rotate(-math.degrees(gg), resample=Image.BICUBIC)
                x, y = S / 2 + r * mmp * math.sin(gg), S / 2 - r * mmp * math.cos(gg)
                im.paste(Image.new("RGB", o.size, mau), (int(x - o.width / 2), int(y - o.height / 2)), o)
        cung("1:1.5 / 50", 53.6, 0.0, 2.7, TRANG)
        cung("114", 53.6, math.radians(118), 2.4, TRANG)
        cung("0.45", 53.6, math.radians(-118), 2.4, CAM)
    thang("mat_truoc.png", S, S, ve)


# ------------------------------------------------------------------ tờ phân cảnh vẽ chì (từ ảnh thật của công ty)
def chi(anh, w, h, rng):
    """Ảnh thật -> nét chì: pha sáng màu (dodge) + nét gạch theo vùng tối."""
    im = Image.open(anh).convert("L")
    t = w / h; W, H = im.size
    if W / H > t:
        cw = int(H * t); x = int((W - cw) * rng.uniform(0.25, 0.75)); im = im.crop((x, 0, x + cw, H))
    else:
        ch = int(W / t); y = int((H - ch) * (0.10 if H > W else 0.5)); im = im.crop((0, y, W, y + ch))
    g = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    g = ndi.gaussian_filter(g, 1.1)
    mo = ndi.gaussian_filter(1 - g, 7)
    net = np.clip(g / np.clip(1 - mo, 0.02, 1), 0, 1) ** 2.4
    toi = 1 - buoc(ndi.gaussian_filter(g, 4), 0.10, 0.62)
    yy, xx = np.mgrid[0:h, 0:w]
    gach = 0.5 + 0.5 * np.sin((xx * 0.8 + yy) * 0.62 + 2.0 * on(rng, h, w, 60, 60, 2))
    gach = gach * (0.6 + 0.4 * on(rng, h, w, 3, 3, 1))
    ra = net * (1 - 0.62 * toi * np.clip(gach, 0, 1)) * (1 - 0.10 * toi)
    return np.clip(ra, 0, 1)


def giay():
    rng = np.random.default_rng(3)
    P = 8; W, H = 297 * P, 210 * P
    # mười hai khuôn hình lấy từ mười hai ảnh khác nhau của công ty, không lặp
    hinh = ["public/hy-garden/front-yard.jpg", "public/careers-shoot.webp", "public/hy-garden/upstairs-workspace.jpg", "public/hy-garden/coffee-workspace.jpg",
            "public/careers-team-moment.webp", "public/hy-garden/trieu-hy-office.jpg", "public/careers-hero-creator.jpg", "public/hero-office-ambient.png",
            "public/images/MIDDLE YARD.jpeg", "public/news/lion-performance.jpg", "public/news/lion-procession.jpg", "public/home/team-briefing.jpg"]
    for t in range(2):
        nen = np.ones((H, W), np.float32) * 0.955
        nen += 0.006 * on(rng, H, W, 14, 14, 3) + 0.005 * on(rng, H, W, 700, 700, 2)
        bw, bh = int(82 * P), int(48 * P)
        for i in range(6):
            cx, cy = int((14 + (i % 3) * 92) * P), int((15 + (i // 3) * 92) * P)
            o = chi(os.path.join(KHO, hinh[t * 6 + i]), bw, bh, rng)
            vung = nen[cy:cy + bh, cx:cx + bw]
            nen[cy:cy + bh, cx:cx + bw] = vung * (0.20 + 0.80 * o)
        im = Image.fromarray((np.clip(nen, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for i in range(6):
            cx, cy = (14 + (i % 3) * 92) * P, (15 + (i // 3) * 92) * P
            for _ in range(3):
                j = lambda: rng.normal(0, 2.2)
                q = [(cx + j(), cy + j()), (cx + bw + j(), cy + j()), (cx + bw + j(), cy + bh + j()), (cx + j(), cy + bh + j())]
                d.line(q + [q[0]], fill=70, width=2)
            for r in range(4):                    # dòng ghi chú: nét nguệch ngoạc, không đọc được
                y = cy + bh + (7 + r * 6.2) * P; x = cx
                het = cx + bw * rng.uniform(0.45, 0.98) if r < 3 else cx + bw * 0.3
                while x < het:
                    L = rng.uniform(4, 13) * P
                    n = int(L / 5); xs = x + np.arange(n) * 5; ys = y + np.cumsum(rng.normal(0, 3.4, n)) * 0.5 + 9 * np.sin(np.arange(n) * rng.uniform(1.0, 1.6))
                    d.line(list(zip(xs, ys)), fill=95, width=3); x += L + 2.2 * P
        a = np.asarray(im, np.float32) / 255
        a = ndi.gaussian_filter(a, 0.7)
        luu(f"giay_{t}.png", np.dstack([a * 0.985, a * 0.965, a * 0.920]))


# ------------------------------------------------------------------ phông văn phòng
def phong():
    """Ảnh văn phòng thật -> tấm phông tuyến tính 16 bit nửa (EXR qua OpenCV không cần: lưu .npy + PNG16)."""
    im = np.asarray(Image.open(os.path.join(KHO, "public/hy-garden/trieu-hy-office.jpg")).convert("RGB"), np.float32) / 255
    lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    H, W = lin.shape[:2]
    le = 724                                        # nới rộng tấm phông mỗi phía để máy lia không lòi mép
    L = np.pad(lin, ((le, le), (le, le), (0, 0)), mode="reflect")
    hh, ww = L.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    xa = np.maximum(np.maximum(le - xx, xx - (le + W)), 0); ya = np.maximum(np.maximum(le - yy, yy - (le + H)), 0)
    ra = np.clip(np.hypot(xa, ya) / 260, 0, 1)[..., None]
    mo = np.dstack([ndi.gaussian_filter(L[..., c], 60) for c in range(3)])
    L = L * (1 - ra) + mo * ra * 0.8 + 0
    Yl = L @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # nở vùng sáng: đèn, biển hộp đèn có độ sáng thật chứ không cụt ở 1.0
    L = L * (1 + 5.0 * buoc(Yl, 0.62, 1.0) + 0.9 * buoc(L[..., 0] - L[..., 2], 0.45, 0.85))[..., None]
    np.save(os.path.join(TAM, "phong.npy"), L.astype(np.float32))
    print("-> phong.npy", L.shape, "le", le, flush=True)


def cua_so():
    """Cửa sổ thật (từ ảnh đội) để phản chiếu trong mặt kính: phần khung và lá cây phía trên đầu người, nối gương xuống dưới."""
    im = Image.open(os.path.join(KHO, "public/home/team-briefing.jpg")).convert("RGB").crop((122, 0, 762, 234))
    a = np.asarray(im, np.float32) / 255
    a = np.vstack([a, a[::-1]])
    luu("cua_so.png", a)


def vach():
    """Vách kính bên phải có hành lang sáng phía sau: dải dọc mềm, sáng về phía trong phòng, tắt dần về phía người xem."""
    h, w = 256, 512
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h
    v = (0.10 + 0.90 * buoc(1 - x, 0.05, 0.85)) * (0.35 + 0.65 * buoc(1 - np.abs(y - 0.45) * 1.7, 0.0, 0.8))
    for c in (0.27, 0.62):                                   # nẹp đứng của vách
        v *= 1 - 0.85 * np.exp(-((x - c) / 0.010) ** 2)
    luu("vach.png", np.dstack([v, v, v]) ** (1 / 2.2))


VIEC = dict(go=go, thang_net=thang_net, thang_khau=thang_khau, vach_chuan=vach_chuan, mat_truoc=mat_truoc, giay=giay, phong=phong, cua_so=cua_so, vach=vach)
if __name__ == "__main__":
    for t in (sys.argv[1:] or VIEC):
        VIEC[t]()
