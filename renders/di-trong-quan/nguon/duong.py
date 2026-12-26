# -*- coding: utf-8 -*-
"""Đường máy: 16 mốc ngang (d), 16 mốc dọc (m), hình bù (fill, bu.json)."""
import os, json
import numpy as np
P_ = [0, .09, .17, .23, .28, .33, .39, .46, .52, .57, .62, .67, .74, .79, .86, 1.]
DUNG = (0, 2, 6, 11, 14)
D = [((-.3, -12.2, 1.75), (-.35, -1.5, 1.55)), ((-.1, -9.2, 1.68), (-.7, -1.5, 1.55)), ((-.05, -6.4, 1.62), (-1.5, -.5, 1.5)), ((-.9, -3.7, 1.6), (-2.4, 1.2, 1.45)),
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
M = [(e, l) for e, l in D]            # đặt lại ở dưới khi chốt khung dọc
