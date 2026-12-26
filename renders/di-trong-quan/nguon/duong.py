# -*- coding: utf-8 -*-
"""Đường máy: 16 mốc ngang (d), 16 mốc dọc (m), hình bù (fill, bu.json)."""
import os, json
import numpy as np
P_ = [0, .09, .17, .23, .28, .33, .39, .46, .52, .57, .62, .67, .74, .79, .86, 1.]
DUNG = (0, 2, 6, 11, 14)
D = [((-.3, -12.2, 1.75), (-.35, -1.5, 1.55)), ((-.1, -9.2, 1.68), (-.7, -1.5, 1.55)), ((0., -6.05, 1.62), (-1.5, -.5, 1.5)), ((-.9, -3.7, 1.6), (-2.4, 1.2, 1.45)),
     ((-1.75, -1.75, 1.6), (-3.0, 2.4, 1.4)), ((-3.6, -.3, 1.62), (-1.9, 3.4, 1.25)), ((-6.5, .35, 1.62), (.9, 1.5, 1.25)), ((-4.7, 2.95, 1.6), (1.0, 2.7, 1.4)),
     ((-1.3, 3.35, 1.6), (3.4, 3.6, 1.45)), ((.95, 3.56, 1.58), (9.0, 3.5, 1.4)), ((2.7, 3.75, 1.56), (9.0, 3.3, 1.4)), ((3.85, 4.45, 1.55), (9.0, 3.0, 1.3)),
     ((3.72, 4.3, 2.55), (9.0, 3.4, 1.9)), ((3.60, 4.27, 3.72), (9.0, 4.2, 3.7)), ((3.1, 4.27, 4.71), (8.5, 4.55, 4.05)), ((2.5, 4.2, 4.95), (8.5, 4.6, 4.15))]
FOV_D, FOV_M, FOV_BU = 76., 50., 88.
BU = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')
def _doc(X, p=P_):
    """Hệ số Hermite đơn điệu từng trục (PCHIP): đi qua đúng mọi mốc, trơn, không vọt quá mốc."""
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(p, np.asarray(X, float))
_K = {}
def tai(bo, s):
    """(mắt, điểm nhìn) tại tiến độ s trên đường cong trơn qua các mốc của bộ `bo`."""
    if bo not in _K: B = {'d': D, 'm': M}[bo]; _K[bo] = (_doc([e for e, _ in B]), _doc([l for _, l in B]))
    a, b = _K[bo]; return a(s), b(s)
def hinh(bo, i):
    """(mắt, điểm nhìn, góc ngang) của một hình."""
    if bo == 'd': return (*D[i], FOV_D)
    if bo == 'm': return (*M[i], FOV_M)
    c = json.load(open(BU))[i]; return c['eye'], c['look'], FOV_BU
# Khung dọc: góc ngang 50 (dọc 79,3), cùng tiến độ; lùi 0,6 tới 1,2 m ở chỗ lùi được, chúc máy xuống 6 tới 13 độ để chủ thể nằm ở 60% trên.
def _m(x, y, z, huong, chuc, xa=6.):
    """Mắt, hướng ngang (độ, 0 = vào trong +Y, 90 = sang phải +X), độ chúc xuống -> (mắt, điểm nhìn)."""
    a, b = np.radians(huong), np.radians(chuc); return (x, y, z), (round(float(x + xa * np.cos(b) * np.sin(a)), 4), round(float(y + xa * np.cos(b) * np.cos(a)), 4), round(float(z - xa * np.sin(b)), 4))
M = [_m(-.32, -13.4, 1.75, 0., 6.), _m(-.14, -10.4, 1.70, -3., 7.), _m(.02, -6.1, 1.64, 4., 8.), _m(-.70, -4.2, 1.62, -15., 8.),
     _m(-1.60, -1.98, 1.62, -14., 9.), _m(-3.60, -.42, 1.64, 34., 10.), _m(-6.35, .95, 1.66, 86., 12.), _m(-5.20, 2.80, 1.62, 92., 9.),
     _m(-1.95, 3.36, 1.62, 88., 8.), _m(.40, 3.56, 1.60, 90., 8.), _m(2.25, 3.74, 1.58, 93., 9.), _m(3.72, 4.36, 1.58, 104., 10.),
     _m(3.66, 4.28, 2.55, 100., 11.), _m(3.52, 4.27, 3.74, 92., 7.), _m(2.62, 4.25, 4.76, 84., 11.), _m(1.95, 4.18, 4.98, 84., 11.)]
