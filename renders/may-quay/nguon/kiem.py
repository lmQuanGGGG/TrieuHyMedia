# -*- coding: utf-8 -*-
"""Kiểm bộ hình đã giao trong out/: đủ tệp, đúng cỡ, dung lượng, lỗ khẩu độ trong suốt đúng chỗ, vùng chữ êm, không cháy, không chớp.

python kiem.py [ngang doc nghi clap lup]      thoát mã 1 nếu có mục không đạt"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
LOI = []


def xet(dat, chu):
    print(("  đạt   " if dat else "  HỎNG  ") + chu)
    if not dat:
        LOI.append(chu)


def mo(p):
    im = Image.open(p); im.load()
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    return a[..., :3], a[..., 3], im.mode


def sang(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255.0          # độ sáng hiển thị (sRGB), 0..1


def bo_khung(ten, W, H, N, moc, tran_mb, vung):
    """vung = (x0, x1, y0, y1) phần trăm khung: chỗ chữ trắng nằm trong đoạn đọc."""
    d = os.path.join(OUT, ten); K = json.load(open(os.path.join(OUT, "khung.json")))[ten]
    ds = [os.path.join(d, f"{k:03d}.webp") for k in range(N)]
    thieu = [os.path.basename(p) for p in ds if not os.path.exists(p)]
    xet(not thieu and len(os.listdir(d)) == N, f"{ten}: đủ {N} khung" + (f", thiếu {thieu[:8]}" if thieu else ""))
    if thieu:
        return
    mb = sum(os.path.getsize(p) for p in ds) / 1e6
    xet(mb < tran_mb, f"{ten}: tổng {mb:.2f} MB (trần {tran_mb})")
    xet(K["so_khung"] == N and len(K["khung"]) == N, f"{ten}: khung.json đủ {N} mục")
    dung, day, mo_ = moc[1], moc[2], moc[3]
    sai_co, dac, thung, ngoai, chay, chu_tb, chu_dinh, chop, lech, trong_het, mep = [], [], [], [], [], [], [], [], [], [], []
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    truoc = []
    for k, p in enumerate(ds):
        rgb, a, _ = mo(p)
        if a.shape != (H, W):
            sai_co.append(k); continue
        y = sang(rgb)
        if k < dung:
            if a.min() < 255:
                dac.append(k)
        else:
            lo = K["khung"][k]["lo"]; cx, cy, r = lo["x"] / 100 * W, lo["y"] / 100 * H, lo["r_ngang"] / 100 * W
            q = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
            # lõi lỗ = vòng tròn lớn nhất mà mọi điểm có alpha đúng 0. Mép được phép mềm vì lúc dừng nét nằm ở vòng trước, lá khẩu hơi nhoè theo
            if (a > 0).any():
                loi = float(q[a > 0].min()); mep.append((r - loi, k))
                if loi < 0.45 * r or r - loi > max(8.0, 0.03 * r):
                    thung.append((k, round(loi / r, 2)))
            n = q > r * 1.22 + 6
            if n.any() and a[n].min() < 255:
                ngoai.append((k, float(a[n].min())))
            if a.max() == 0:
                trong_het.append(k)
            t = a < 128                                                     # tâm lỗ đo trên hình so với khung.json
            if t.any() and r * 1.1 < H / 2:
                lech.append((float(np.hypot(xx[t].mean() + 0.5 - cx, yy[t].mean() + 0.5 - cy)), k))
        c = float(((rgb.min(2) >= 252) & (a > 250)).mean())
        chay.append((c, k))
        if k <= moc[0]:
            x0, x1, y0, y1 = [int(round(v / 100 * n)) for v, n in zip(vung, (W, W, H, H))]
            v = y[y0:y1, x0:x1]; chu_tb.append(float(v.mean())); chu_dinh.append(float(np.percentile(v, 99.5)))
        # chớp: sai phân bậc hai theo thời gian ở độ sáng gộp ô 8x8, chỉ xét ô phẳng (viền vật xê dịch theo máy nên không tính), đoạn máy trôi chậm
        o = (y * a / 255)[:H // 8 * 8, :W // 8 * 8].reshape(H // 8, 8, W // 8, 8).mean((1, 3)) * 255; truoc.append(o)
        if k >= 2 and (k <= moc[0] or dung + 2 <= k <= day):
            g = truoc[-2]; phang = ndi.maximum_filter(g, 3) - ndi.minimum_filter(g, 3) < 6
            s = np.abs(truoc[-3] - 2 * g + truoc[-1])[phang]
            chop.append((float(np.sqrt((s ** 2).mean())), k - 1, float(np.percentile(s, 99.9))))
        if len(truoc) > 3:
            truoc.pop(0)
    xet(not sai_co, f"{ten}: mọi khung {W}x{H}" + (f", sai {sai_co[:6]}" if sai_co else ""))
    xet(not dac, f"{ten}: trước khung {dung:03d} đặc hoàn toàn" + (f", hở {dac[:6]}" if dac else ""))
    xet(not thung, f"{ten}: từ khung {dung:03d} lòng lỗ alpha đúng 0, dải mép mềm nhất ở khung dừng {max(m for m, k in mep if k <= day):.1f} px" + (f", sai {thung[:4]}" if thung else ""))
    xet(not ngoai, f"{ten}: ngoài lỗ đặc 255" + (f", hở {ngoai[:4]}" if ngoai else ""))
    if lech:
        xet(max(lech)[0] < 1.5, f"{ten}: tâm lỗ trên hình lệch khung.json nhiều nhất {max(lech)[0]:.2f} px (khung {max(lech)[1]:03d})")
    _, a, _ = mo(ds[-1])
    xet(max(a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]) == 0 and a.max() == 0, f"{ten}: khung cuối trống cả bốn góc")
    xet(len(trong_het) <= 2, f"{ten}: lá khẩu còn chuyển động tới sát khung cuối (khung trống hẳn: {trong_het})")
    xet(max(chay)[0] < 0.002, f"{ten}: cháy trắng nhiều nhất {max(chay)[0] * 100:.3f}% (khung {max(chay)[1]:03d})")
    xet(max(chu_tb) < 0.28, f"{ten}: vùng chữ sáng trung bình {min(chu_tb) * 100:.1f} tới {max(chu_tb) * 100:.1f}%, đỉnh 99,5% là {max(chu_dinh) * 100:.0f}%")
    giua = float(np.median([c[0] for c in chop]))
    xet(max(chop)[0] < 1.0 and max(chop)[0] < 1.5 * giua, f"{ten}: vùng phẳng không chớp, lệch {giua:.2f}/255, khung nhiều nhất {max(chop)[0]:.2f} (khung {max(chop)[1]:03d}), đỉnh 99,9% là {max(c[2] for c in chop):.1f}")


def nghi():
    for t, co, thung in (("nghi-ngang-1", (2560, 1600), 0), ("nghi-ngang-2", (2560, 1600), 1), ("nghi-doc-1", (1170, 2080), 0), ("nghi-doc-2", (1170, 2080), 1)):
        p = os.path.join(OUT, t + ".webp")
        if not os.path.exists(p):
            xet(False, f"{t}: thiếu"); continue
        rgb, a, _ = mo(p); H, W = a.shape
        giua = a[H // 2 - 3:H // 2 + 3, W // 2 - 3:W // 2 + 3].max()
        xet((W, H) == co and (giua == 0 if thung else a.min() == 255), f"{t}: {W}x{H}, {os.path.getsize(p) / 1e3:.0f} KB, " + ("lỗ trong suốt" if thung else "đặc"))
        # phải trùng khung nhỏ tương ứng
        bo, k = ("ngang", 0) if t == "nghi-ngang-1" else ("ngang", 52) if t == "nghi-ngang-2" else ("doc", 0) if t == "nghi-doc-1" else ("doc", 46)
        q = os.path.join(OUT, bo, f"{k:03d}.webp")
        if os.path.exists(q):
            b, _, _ = mo(q); h, w = b.shape[:2]
            c = np.asarray(Image.fromarray(rgb.astype(np.uint8)).resize((w, h), Image.BOX)).astype(np.float32)
            xet(np.abs(c - b).mean() < 3.0, f"{t}: khớp khung {bo}/{k:03d}, lệch trung bình {np.abs(c - b).mean():.2f}/255")


def clap():
    d = os.path.join(OUT, "clap"); ds = [os.path.join(d, f"{k:02d}.webp") for k in range(16)]
    xet(all(os.path.exists(p) for p in ds), "clap: đủ 16 khung")
    A = [mo(p) for p in ds if os.path.exists(p)]
    xet(all(a.shape == (1360, 1600) for _, a, _ in A), "clap: mọi khung 1600x1360")
    xet(all(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) == 0 for _, a, _ in A), "clap: nền trong suốt, không vật nào chạm mép hình")
    O = json.load(open(os.path.join(d, "o.json"))); o = O["o"] if isinstance(O, dict) and "o" in O else O
    print("        o.json:", json.dumps(o, ensure_ascii=False)[:420])
    y0 = int(1360 * 0.62)
    dy = max(float(np.abs(A[0][0][y0:] - x[0][y0:]).mean()) for x in A)
    xet(dy < 0.8, f"clap: phần bảng đứng yên giữa các khung, lệch {dy:.2f}/255; tổng {sum(os.path.getsize(p) for p in ds) / 1e6:.2f} MB")


def lup():
    a = mo(os.path.join(OUT, "lup.webp")); b = mo(os.path.join(OUT, "lup-bong.webp")); J = json.load(open(os.path.join(OUT, "lup.json")))
    xet(a[1].shape == (1200, 1200) and b[1].shape == (1200, 1200), "lup: hai hình 1200x1200")
    yy, xx = np.mgrid[0:1200, 0:1200]; q = np.hypot(xx + 0.5 - J["tam"]["x"] * 12, yy + 0.5 - J["tam"]["y"] * 12); r = J["ban_kinh"] * 12
    t = a[1][q < r * 0.96]
    xet(t.mean() < 14, f"lup: vùng kính trong gần hết, alpha trung bình {t.mean():.1f}/255, cao nhất {t.max():.0f}")
    vien = a[1][(q > r * 1.05) & (q < r * 1.10)]
    xet(vien.min() > 250, f"lup: vành liền ngay ngoài bán kính ghi trong lup.json (alpha thấp nhất {vien.min():.0f})")
    xet(max(b[1][0].max(), b[1][:, 0].max(), b[1][-1].max(), b[1][:, -1].max()) <= 6, "lup: bóng tắt hẳn trước khi chạm mép hình")


if __name__ == "__main__":
    v = sys.argv[1:] or ["ngang", "doc", "nghi", "clap", "lup"]
    for t in v:
        print(t)
        if t == "ngang":
            bo_khung("ngang", 1600, 1000, 96, (14, 52, 64, 81, 95), 7.5, (0, 42, 26, 90))
        elif t == "doc":
            bo_khung("doc", 900, 1600, 84, (12, 46, 56, 71, 83), 4.5, (0, 100, 8, 42))
        else:
            {"nghi": nghi, "clap": clap, "lup": lup}[t]()
    print(f"\n{len(LOI)} mục hỏng" if LOI else "\nTất cả đạt")
    sys.exit(1 if LOI else 0)
