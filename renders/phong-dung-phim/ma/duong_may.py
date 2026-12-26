# -*- coding: utf-8 -*-
"""Đường máy của trang: (tiến độ, mắt, điểm nhìn). Khung ngang góc ngang 62 độ, khung dọc 50 độ, hình bù 88 độ."""
import json, os

GOC = dict(d=62., m=50., fill=88.)
D = [
    (0.00, (-1.9, -3.3, 1.62), (0.25, 0.7, 1.05), 'cả căn phòng'),
    (0.08, (-1.25, -2.1, 1.5), (0.0, 0.6, 1.0), None),
    (0.14, (-0.95, -1.2, 1.44), (-0.1, 0.6, 0.98), None),
    (0.20, (-0.72, -0.80, 1.42), (-0.12, 0.62, 0.98), 'kịch bản, phân cảnh'),
    (0.32, (-0.62, -0.66, 1.36), (-0.10, 0.62, 0.97), None),
    (0.42, (-0.12, -0.88, 1.36), (-0.10, 0.65, 1.02), 'chính diện'),
    (0.52, (0.10, -0.80, 1.30), (-0.08, 0.65, 1.02), None),
    (0.62, (0.78, -0.72, 1.40), (-0.06, 0.62, 0.98), 'từ bên phải, qua bảng điều khiển và tai nghe'),
    (0.72, (0.85, -0.55, 1.28), (0.0, 0.65, 1.0), None),
    (0.82, (0.10, -0.86, 1.32), (-0.10, 0.66, 1.04), 'nhìn lại cả bàn'),
    (0.91, (0.2, -0.35, 1.22), (0.2, 0.72, 1.18), None),
    (1.00, (0.22, -0.04, 1.20), (0.22, 0.72, 1.20), None),
]
M = [
    (0.00, (0.15, -3.6, 1.6), (0.2, 0.7, 1.1), None),
    (0.10, (0.1, -1.9, 1.5), (0.2, 0.7, 0.95), None),
    (0.20, (-0.15, -0.45, 1.46), (0.12, 0.55, 0.72), None),
    (0.45, (0.2, -0.47, 1.42), (0.22, 0.55, 0.72), None),
    (0.65, (0.5, -0.45, 1.46), (0.3, 0.55, 0.72), None),
    (0.85, (0.22, -0.42, 1.40), (0.22, 0.60, 0.80), None),
    (1.00, (0.22, -0.30, 1.30), (0.22, 0.66, 0.95), None),
]
MOC = dict(d=D, m=M)


def bu():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bu.json')
    return json.load(open(p)) if os.path.exists(p) else []


THAT = [(2, 3, .5), (4, 5, .5), (6, 7, .5)]       # ba góc thử nằm giữa hai mốc d, cho out/check.py


def goc_may(bo, i):
    """(mắt, điểm nhìn, góc ngang) của hình thứ i trong bộ d, m, fill hoặc that."""
    if bo == 'that':
        a, b, t = THAT[i]
        tron = lambda k: tuple(round(x + (y - x) * t, 5) for x, y in zip(D[a][k], D[b][k]))
        return tron(1), tron(2), GOC['d']
    if bo == 'fill':
        c = bu()[i]
        return tuple(c['eye']), tuple(c['look']), GOC['fill']
    return MOC[bo][i][1], MOC[bo][i][2], GOC[bo]


def so_goc(bo):
    return len(bu()) if bo == 'fill' else len(THAT) if bo == 'that' else len(MOC[bo])
