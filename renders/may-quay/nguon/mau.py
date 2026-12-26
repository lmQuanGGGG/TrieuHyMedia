# -*- coding: utf-8 -*-
"""Đọc EXR, chỉnh màu phim (một đường cong duy nhất cho cả bộ), ghi ảnh."""
import OpenEXR
import numpy as np


def doc(duong):
    with OpenEXR.File(duong, separate_channels=True) as f:
        c = f.channels()
        a = [c[k].pixels.astype(np.float32) for k in "RGBA" if k in c]
    return np.dstack(a)


def cong(x, vai=0.26, p=1.25, tran=0.975):
    """Giữ nguyên vùng tối và giữa; vai phim dài, vùng sáng gấp 4 lần trắng vẫn còn sắc độ, không cháy cụt."""
    u = np.maximum(x - vai, 0) / (1 - vai)
    return np.where(x <= vai, x, vai + (tran - vai) * u / (1 + u ** p) ** (1 / p))


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - 0.055)


def cham(L, phoi=1.0):
    """Tuyến tính -> sRGB hiển thị. Vùng sáng gắt ngả dần về trắng ấm như phim, đen giữ hơi xanh đêm."""
    L = np.maximum(L, 0) * phoi
    Y = (L @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    t = np.clip((Y - 0.9) / 5.0, 0, 1)
    L = L * (1 - 0.55 * t) + Y * 0.55 * t
    v = srgb(cong(L))
    v = v + 0.012 * np.array([0.15, 0.55, 1.0], np.float32) * (1 - np.clip(v / 0.25, 0, 1)) ** 2 * 0.6
    return np.clip(v, 0, 1)
