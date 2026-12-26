# -*- coding: utf-8 -*-
"""Thang số khắc trên ống kính, chép từ renders/may-quay/nguon/hoa_tiet.py.
  TEX=<thư-mục-ảnh> MQ_CHU=<nơi giải nén gói npm @fontsource/barlow (OFL)> python mq_hoa_tiet.py"""
import glob, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TAM = os.environ.get("TEX", "/tmp/tex")
PHONG_CHU = os.environ.get("MQ_CHU", "/tmp")


def chu(co, dam=500, hep=True):
    ten = f"barlow{'-semi-condensed' if hep else ''}-latin-{dam}-normal"
    ttf = os.path.join(TAM, ten + ".ttf")
    if not os.path.exists(ttf):
        from fontTools.ttLib import TTFont
        nguon = glob.glob(os.path.join(PHONG_CHU, "**", ten + ".woff2"), recursive=True)[0]
        f = TTFont(nguon); f.flavor = None; f.save(ttf)
    return ImageFont.truetype(ttf, co)


# ------------------------------------------------------------------ thang số khắc
def vach(d, x, y0, y1, day, mau):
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
            vach(d, x, 0, 4.2 * P, 0.30 * P, TRANG)
            if s == "∞":
                vo_cuc(d, x, 5.4 * P, P, TRANG)
            else:
                so(im, d, x, 5.0 * P, s, int(4.5 * P), TRANG)
        ms = [0.45 + 0.01 * i for i in range(15)] + [0.6 + 0.02 * i for i in range(20)] + [1 + 0.1 * i for i in range(10)] + [2 + 0.25 * i for i in range(4)] + [3, 3.5, 4, 5, 6, 8, 10, 15, 25]
        for m in ms:
            vach(d, goc(m) * W, 0, 2.0 * P, 0.18 * P, TRANG)
        for ft, s in [(1.5, "1.6"), (1.75, "1.9"), (2, "2"), (2.25, "2.3"), (2.5, "2.6"), (3, "3"), (3.5, "3.6"), (4, "4"), (5, "5"), (7, "7"), (10, "10"), (15, "15"), (30, "30"), (1e9, "∞")]:
            x = goc(ft * 0.3048) * W + 0.0 * P
            vach(d, x, H - 4.2 * P, H, 0.30 * P, CAM)
            if s == "∞":
                vo_cuc(d, x, H - 10.0 * P, P, CAM)
            else:
                so(im, d, x, H - 5.0 * P, s, int(4.3 * P), CAM, neo="r")
        for i in range(60):
            ft = 1.5 + i * 0.0833 * (1 + i / 25)
            vach(d, goc(ft * 0.3048) * W, H - 2.0 * P, H, 0.18 * P, CAM)
    thang("thang_net.png", W, H, ve)


def thang_khau():
    """Vòng khẩu độ: chu vi ~ 306 mm × 14 mm, 30 px/mm."""
    P = 30; W, H = int(306 * P), int(14 * P)

    def ve(im, d):
        for dau, mau in ((0.06, TRANG), (0.56, CAM)):
            for i, s in enumerate(["1.5", "2", "2.8", "4", "5.6", "8", "11", "16", "22"]):
                x = (dau + 0.040 * i + (0.0 if i else 0.006)) * W
                vach(d, x, H - 4.0 * P, H, 0.30 * P, mau)
                so(im, d, x, H - 4.9 * P, s, int(5.0 * P), mau, neo="r")
                if i < 8:
                    for k in (1, 2):
                        vach(d, x + k / 3 * 0.040 * W, H - 2.2 * P, H, 0.18 * P, mau)
    thang("thang_khau.png", W, H, ve)


def vach_chuan():
    """Vòng cố định giữa hai thang: vạch chuẩn trắng, cặp số độ sâu nét."""
    P = 30; W, H = int(318 * P), int(9 * P)

    def ve(im, d):
        for g, mau in ((0.22, TRANG), (0.72, CAM)):
            x = g * W
            vach(d, x, 0, H, 0.45 * P, TRANG)
            for i, s in enumerate(["4", "8", "16", "22"]):
                dx = (4.2 + 5.2 * i) * P
                for sg in (-1, 1):
                    vach(d, x + sg * dx, 0, 2.4 * P, 0.2 * P, mau)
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


if __name__ == "__main__":
    chu(20, 500, False)
    for f in (thang_net, thang_khau, vach_chuan, mat_truoc):
        f()
