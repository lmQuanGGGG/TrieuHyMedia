# -*- coding: utf-8 -*-
"""Mốc máy của khung ngang (d), khung dọc (m) và hình bù (fill). Đường cong nối mốc: Catmull-Rom hướng tâm theo tiến độ."""
import math
import numpy as np

P = (0., .10, .20, .30, .37, .46, .54, .63, .70, .79, .86, 1.)
LOP = [(('nen',), ('den1', 'den2', 'den3', 'den4', 'den5')), (('nen',), ('den1', 'den2', 'den3', 'den4', 'den5')), (('nen',), ('den1',)), (('nen', 'den1'), ()),
       (('nen', 'den1'), ('den2',)), (('nen', 'den1', 'den2'), ()), (('nen', 'den1', 'den2'), ('den3',)), (('nen', 'den1', 'den2', 'den3'), ()),
       (('nen', 'den1', 'den2', 'den3'), ('den4',)), (('nen', 'den1', 'den2', 'den3', 'den4'), ()), (('nen', 'den1', 'den2', 'den3', 'den4'), ('den5',)), (('nen', 'den1', 'den2', 'den3', 'den4', 'den5'), ())]
DUNG = (0, 2, 4, 6, 8, 10, 11)
DU = ('nen', 'den1', 'den2', 'den3', 'den4', 'den5')

D = [((.5, -6.6, 1.62), (0., 2., 1.3)),
     ((-.6, -4.4, 1.6), (-1.6, 1.6, 1.15)),
     ((-1.5, -1.1, 1.5), (-3.65, 1.85, .95)),
     ((-.9, -2.4, 1.56), (-.6, 1.4, 1.1)),
     ((.15, -2.9, 1.62), (1.15, .8, 1.12)),
     ((1.2, -2.3, 1.55), (2.6, .6, 1.0)),
     ((1.7, -1.75, 1.5), (3.0, .6, .85)),
     ((.3, -2.35, 1.5), (0., 2.1, 1.1)),
     ((-.6, -.9, 1.42), (-.20, 1.9, 1.05)),
     ((1.2, -.5, 1.5), (3.0, 2.2, 1.05)),
     ((1.9, .1, 1.45), (3.4, 2.5, .95)),
     ((-.2, -6.0, 1.95), (.1, 1.6, 1.2))]


def ngam(mat, vat, y=.30, x=.5, fov=48., ti=9 / 16):
    """Điểm nhìn sao cho vật rơi vào chỗ (x, y) của khung, tính từ góc trên trái theo phần khung."""
    e, v = np.array(mat, float), np.array(vat, float)
    d = v - e
    az, cao = math.atan2(d[0], d[1]), math.atan2(d[2], math.hypot(d[0], d[1]))
    tx = math.tan(math.radians(fov / 2))
    ty = tx / ti
    chui = cao - math.atan((1 - 2 * y) * ty)
    # lệch ngang: xoay sao cho vật nằm ở x
    k = math.hypot(1, 0) * math.cos(chui) - math.sin(chui) * 0
    az2 = az - math.atan((2 * x - 1) * tx / max(.2, math.cos(cao - chui) and math.cos(chui) + (1 - 2 * y) * ty * -math.sin(chui) * -1))
    L = np.linalg.norm(d)
    return tuple(round(float(q), 3) for q in e + L * np.array([math.sin(az2) * math.cos(chui), math.cos(az2) * math.cos(chui), math.sin(chui)]))


def _m(mat, vat, y=.30, x=.5):
    return (tuple(mat), ngam(mat, vat, y, x))


# khung dọc: máy lùi hơn khung ngang, chúi xuống để vật chính nằm nửa trên, 42% dưới là sàn
M = [_m((.35, -7.2, 1.62), (.30, 1.9, 1.05), .315),
     _m((-.45, -5.1, 1.60), (-1.25, 1.9, .95), .31),
     _m((-1.15, -1.75, 1.52), (-2.95, 2.20, .85), .31),
     _m((-.80, -3.0, 1.56), (-.65, 1.7, .95), .31),
     _m((.25, -4.05, 1.62), (1.05, -1.0, 1.25), .32),
     _m((1.15, -3.2, 1.56), (2.5, .5, .95), .32),
     _m((1.75, -2.55, 1.52), (3.38, .2, .72), .33),
     _m((.25, -3.1, 1.52), (.05, 1.9, .95), .31),
     _m((-.25, -1.00, 1.46), (.03, 1.95, .72), .335),
     _m((1.05, -.55, 1.50), (2.9, 2.2, .95), .31),
     _m((2.25, .52, 1.48), (3.55, 2.66, .90), .32),
     _m((-.10, -6.7, 1.95), (.25, 1.9, 1.05), .315)]
FOV = {'d': 66., 'm': 48., 'fill': 88.}
