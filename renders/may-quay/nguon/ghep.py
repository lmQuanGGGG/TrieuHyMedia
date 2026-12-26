# -*- coding: utf-8 -*-
"""Ghép: lượt chính (EXR) + phản chiếu mặt kính -> chỉnh màu -> WebP có alpha.

python ghep.py --kieu ngang --vao THU_MUC_EXR --ra THU_MUC_WEBP --khung 0-95 [--thu 0.5] [--cl 80]"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from canh import ma_tran_may
from chung import GOC, KHO
from duong_may import Duong, buoc
from mau import cham, doc
from phan_chieu import phan_chieu

PHOI = 1.25


def sach_alpha(A):
    """Alpha của Cycles không được khử hạt: lác đác vài mẫu không lọt qua kính để lại chấm trong lòng lỗ và chấm hở trên lá khẩu.
    Trong lỗ ép về đúng 0, ngoài lỗ đúng 1, chỉ dải mép (kể cả phần nhoè do lấy nét) giữ giá trị chuyển tiếp, lọc nhẹ cho mượt."""
    m5, m3 = ndi.median_filter(A, 5), ndi.median_filter(A, 3)
    mep = ndi.maximum_filter(m5, 7) - ndi.minimum_filter(m5, 7) > 0.02
    b = ndi.gaussian_filter(m3, 0.45)
    b = np.where(b < 0.006, 0.0, np.where(b > 0.994, 1.0, b))
    return np.where(mep, b, np.where(m5 > 0.5, 1.0, 0.0)).astype(np.float32)


def mau_sau_lo(D, W, H):
    """Màu trung bình của phần ảnh đội nằm sau lỗ ở khung dừng (ảnh phủ kín khung, canh giữa như trang), đổi ngược về tuyến tính trước đường cong phim."""
    im = Image.open(os.path.join(KHO, "public", "home", "team-briefing.jpg")).convert("RGB")
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; b = np.asarray(im.crop((x, y, x + W, y + H))).astype(np.float32) / 255
    r = LO[D.kieu][D.moc[1]]["lo"]["r_ngang"] / 100 * W
    q = np.hypot(np.arange(W)[None, :] + 0.5 - W / 2, np.arange(H)[:, None] + 0.5 - H / 2); dich = b[q < r * 0.8].mean(0)
    x = np.linspace(0, 6, 60001, dtype=np.float32); t = cham(np.repeat(x[:, None], 3, 1), 1.0)
    return np.array([np.interp(dich[c], t[:, c], x) for c in range(3)], np.float32) / PHOI


def lo_truoc_dung(D, k, vao, W, H):
    """Mấy khung trước khung dừng lỗ còn là tấm lót phát sáng. Trả về (mặt nạ lỗ, màu hiển thị) để ghép lại chấm sáng đó đúng cách trình duyệt
    ghép ảnh đội sau lỗ ở khung dừng: màu lên dần tới đúng màu ảnh, mép hoà cùng kiểu, nên lúc lỗ hoá trong suốt không nháy, không đổi cỡ."""
    d, n = D.moc[1], 9
    w = float(buoc((k - d + n) / n)); p = os.path.join(vao, f"{d:03d}.exr")
    if k >= d or w <= 0 or not os.path.exists(p):
        return None
    lo, lo0 = LO[D.kieu][k]["lo"], LO[D.kieu][d]["lo"]
    A = 1 - sach_alpha(np.clip(doc(p)[..., 3], 0, 1))                    # hình lỗ ở khung dừng, dời và co tới chỗ lỗ của khung này
    cx, cy, co = lo["x"] / 100 * W, lo["y"] / 100 * H, lo["r_ngang"] / lo0["r_ngang"]
    b = int(lo["r_ngang"] / 100 * W * 2 + 14); x0, y0 = int(cx) - b, int(cy) - b
    yy, xx = np.mgrid[y0:y0 + 2 * b, x0:x0 + 2 * b].astype(np.float32) + 0.5
    m = np.zeros((H, W), np.float32)
    m[y0:y0 + 2 * b, x0:x0 + 2 * b] = ndi.map_coordinates(A, [(yy - cy) / co + H / 2 - 0.5, (xx - cx) / co + W / 2 - 0.5], order=1)
    return m[..., None], w * TAM_LOT, cham(w * mau_sau_lo(D, W, H)[None, None], PHOI)[0, 0]


TAM_LOT = np.array([0.462, 0.392, 0.341], np.float32) / 1.25             # màu tấm lót sau lá khẩu, xem vat_lieu.lot_sang và dung.py
LO = {t: v["khung"] for t, v in json.load(open(os.path.join(GOC, "out", "khung.json"))).items() if t in ("ngang", "doc")}


def khung(D, k, vao, E, M, ns=24):
    a = doc(os.path.join(vao, f"{k:03d}.exr"))
    H, W = a.shape[:2]
    q = D.tai(k)
    C, A = a[..., :3], np.clip(a[..., 3], 0, 1)
    A = sach_alpha(A) if k >= D.moc[1] else np.ones_like(A)          # trước khung dừng: tấm lót che lỗ nên đặc hoàn toàn
    if q["pc"] > 0:
        C = C + phan_chieu(q, W, H, E, M, ns) * q["pc"] * A[..., None]
    L = lo_truoc_dung(D, k, vao, W, H)
    if L is not None:
        m, lot, mau_lo = L
        goc = np.maximum(C - m * lot, 0) / np.maximum(1 - m, 1e-3)
        vien = (m[..., 0] > 0.003); y0, y1 = np.where(vien.any(1))[0][[0, -1]]; x0, x1 = np.where(vien.any(0))[0][[0, -1]]
        o = np.s_[max(y0 - 8, 0):y1 + 9, max(x0 - 8, 0):x1 + 9]
        goc[o] = np.maximum(goc[o], ndi.minimum_filter(C[o], (9, 9, 1)))                  # mép chấm sáng lệch vài phần trăm so với mặt nạ: không cho tối hơn lá khẩu quanh đó
        v = cham(goc, PHOI)
        return v * (1 - m) + mau_lo * m, A
    return cham(C / np.maximum(A, 1e-3)[..., None], PHOI), A


def ghi(duong, v, A, cl=80):
    v8 = (v * 255 + 0.5).astype(np.uint8)
    if A.min() < 0.999:
        v8 = np.dstack([v8, (A * 255 + 0.5).astype(np.uint8)])
    tam = duong + ".tam"
    Image.fromarray(v8).save(tam, "WEBP", quality=cl, method=6, alpha_quality=95)
    os.replace(tam, duong)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kieu", default="ngang"); p.add_argument("--vao", required=True); p.add_argument("--ra", required=True)
    p.add_argument("--khung", default="0-95"); p.add_argument("--toan-canh", required=True); p.add_argument("--cl", type=int, default=80); p.add_argument("--ten", default="{:03d}.webp")
    a = p.parse_args()
    os.makedirs(a.ra, exist_ok=True)
    D = Duong(a.kieu).chuan_day(); M = ma_tran_may(); E = doc(a.toan_canh)[..., :3]
    ks = []
    for s in a.khung.split(","):
        x, y = (s.split("-") + [s])[:2] if "-" in s else (s, s)
        ks += list(range(int(x), int(y) + 1))
    for k in ks:
        if not os.path.exists(os.path.join(a.vao, f"{k:03d}.exr")):
            print(f"{k:03d} chua co EXR, bo qua", flush=True); continue
        t = time.time()
        v, A = khung(D, k, a.vao, E, M)
        ghi(os.path.join(a.ra, a.ten.format(k)), v, A, a.cl)
        print(f"{k:03d} {time.time() - t:.1f}s alpha0={float((A == 0).mean()):.4f}", flush=True)
