# -*- coding: utf-8 -*-
"""Ghép cả phim trường: phòng, phông, ghế, năm góc và năm ngọn đèn. Mỗi nguồn sáng thuộc một nhóm đèn của Cycles."""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix
import cong_cu
from cong_cu import *
import vat_lieu as V
import phong as P
from phong import Rx, Ry, Rz, Tr, tru, ong_noi, nhom, nep_day, day_san, X0, X1, Y1
import do_den as D
import do_go as G

NHOM = ('nen', 'den1', 'den2', 'den3', 'den4', 'den5')
GHE = (.25, 1.9)
DEN1, DEN2 = (-2.42, 2.78), (1.88, 1.22)
CHAO4, CHAN4 = (-1.05, .86, 2.36), (-1.86, 2.78)


def huong_toi(p, dich):
    """Góc xoay Z và góc chúi để trục +Y của vật ở p chỉ vào dich."""
    d = Vector(dich) - Vector(p)
    return math.degrees(math.atan2(-d.x, d.y)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


def goc_1():
    G.goc_tro_chuyen()
    nhom('goc-1')
    D.den_cay('den-cay', *DEN1, den='den1', w=62.)
    x, y = DEN1
    day_san('den-cay-day', [(x + .10, y + .08), (x + .34, y + .32), (x + .10, y + .72), (x - .55, 3.90), (-3.85, 3.915), (-4.18, 3.93), (-4.20, 3.945, .08), (-4.20, 3.945, .27)], .0034, '#1A1A1A', hat=4)
    ds = [(hop('hop', .11, .065, .11, .006, 2), Tr(x_, Y1 - .033, .29), 0) for x_ in (-4.20, -4.36)] + [(*ong_noi((-4.28, Y1 - .022, .40), (-4.28, Y1 - .022, 4.19), .0125, 14), 1)]
    ds += [(hop('hop', .24, .05, .035, .004, 2), Tr(-4.28, Y1 - .026, .385), 0)]
    dat('o-cam-trai', gop('o-cam-trai', ds), [V.sat_son('#3A3C3E', .5), V.nhom_xuoc('#7D7F7F', .42)], tron=35)


def goc_2():
    import do_quay
    do_quay.may_quay()
    nhom('goc-2')
    x, y = DEN2
    cao = 2.36
    dich = (.95, -1.42, 1.22)
    xo, ng = huong_toi((x, y, cao + .215), dich)
    D.chan_c('chan-den-2', x, y, cao, xoay=70)
    D.dau_fresnel('den-2', Tr(x, y, cao + .025) @ Rz(xo), ng, 1.12, 'den2', 170., 3200, 42, (62, 60, 40, 46))
    # viền sáng cho máy và chân ba: cùng chỗ, cùng hướng với đầu đèn nhưng chỉ rọi vào máy quay, để vệt sáng trên sàn không gắt (chỗ đó có chữ)
    k = bpy.data.collections.new('nhan-vien-sang')
    for o in bpy.data.objects:
        if o.get('tram') == 'may-quay':
            k.objects.link(o)
    g = bpy.data.objects['den-2-roi']
    v = D.nguon('den-2-vien', 'SPOT', g.matrix_world.copy(), 520., 3200, 'den2', spot_size=math.radians(42), spot_blend=.6, shadow_soft_size=.075)
    v.light_linking.receiver_collection = k
    # dây đèn: rủ từ đuôi đầu đèn, quấn quanh cột hai vòng rồi xuống sàn, chạy về nẹp
    u = Rz(xo).to_3x3() @ Vector((0, -1, 0))
    q = Vector((x, y, 0))
    pts = [q + u * .19 + Vector((0, 0, cao + .27)), q + u * .30 + Vector((0, 0, cao + .05)), q + u * .17 + Vector((0, 0, cao - .45)), q + u * .035 + Vector((0, 0, cao - .85))]
    for i in range(9):
        a = i * .9
        pts.append(q + Vector((.026 * math.cos(a), .026 * math.sin(a), cao - 1.0 - i * .09)))
    pts += [q + Vector((.05, -.03, .42)), q + Vector((.14, -.10, .06)), q + Vector((.22, -.24, .0056)), Vector((2.16, .52, .0056)), Vector((2.10, -.10, .0056)), Vector((2.20, -.70, .0056)), Vector((2.16, -1.10, .0056))]
    dat('den-2-day', ong('d', nam_san(duong_cong(pts, 6), .0046), .0046, 8), V.cao_su('#141415', .5), tron=60)
    nep_day('nep-1', [(4.94, -1.12), (1.90, -1.16)])
    # hộp điện nối ở đầu nẹp và ổ cắm trên tường phải
    ds = [(hop('h', .11, .11, .065, .006, 2), Tr(X1 - .033, -1.12, .30) @ Ry(90) @ Tr(-.055, 0, -.032), 0), (hop('h', .11, .11, .065, .006, 2), Tr(X1 - .033, -1.29, .30) @ Ry(90) @ Tr(-.055, 0, -.032), 0), (*ong_noi((X1 - .022, -1.205, .42), (X1 - .022, -1.205, 4.19), .0125, 14), 1), (hop('h', .05, .26, .035, .004, 2), Tr(X1 - .026, -1.205, .40), 0)]
    dat('o-cam-phai', gop('o-cam-phai', ds), [V.sat_son('#3A3C3E', .5), V.nhom_xuoc('#7D7F7F', .42)], tron=35)
    dat('o-cam-day', ong('d', duong_cong([(4.90, -1.12, .010), (4.955, -1.12, .03), (4.958, -1.12, .14), (4.956, -1.12, .29)], 6), .0055, 8), V.cao_su('#141415', .5), tron=60)


def goc_3():
    import do_nghe
    do_nghe.xe_do_nghe()
    do_nghe.do_dua_tuong()


def goc_4():
    G.ghe_banh(*GHE, 0) if False else G.ghe_banh(GHE[0], GHE[1], -9)
    G.ban_nho(-.56, 2.10)
    nhom('goc-4')
    M = D.chao_bat_giac('chao', CHAO4, (GHE[0], GHE[1] + .02, .55), 'den4', 26., 4300)
    D.can_dai('chao', CHAN4, M, xoay=15)
    x, y = CHAN4
    c = M @ Vector((0, 0, -.68))
    day_san('chao-day', [(c.x, c.y, c.z), (c.x - .05, c.y + .08, c.z - .30), (x + .22, y - .32, 2.02), (x + .05, y - .03, 1.62), (x + .032, y + .01, 1.0), (x + .034, y + .02, .40), (x + .11, y + .16, .02), (x + .30, y + .42), (x + .20, 3.70), (-2.6, 3.88), (-3.9, 3.925)], .0042, '#141415', hat=9)


def goc_5():
    G.ban_dung()
    nhom('ban-dung')
    z = .7402
    D.den_ban('den-ban', 3.045, 2.845, z, -46, 'den5', 40.)
    day_san('ban-day', [(3.50, 2.79, .80), (3.50, 2.93, .76), (3.52, 2.985, .60), (3.60, 2.99, .20), (3.72, 3.05), (3.95, 3.40), (4.36, 3.80), (4.40, 3.945, .06), (4.40, 3.945, .27)], .0036, '#161617', hat=5)
    day_san('ban-day-2', [(3.045, 2.92, .752), (3.05, 2.965, .748), (3.05, 2.995, .55), (3.06, 3.00, .16), (3.10, 3.12), (2.90, 3.50), (2.56, 3.84), (2.52, 3.945, .08), (2.52, 3.945, .27)], .0030, '#161617', hat=6)
    G.ghe_dau('ghe-dau', 3.05, 1.72, 24) if hasattr(G, 'ghe_dau') else None


def anh_nen():
    """Ánh trời dội từ dãy cửa cao bên trái (mềm, rất dịu) và đèn an toàn ấm ở cửa kho phía sau lưng máy."""
    M = Tr(-4.80, -1.8, 3.05) @ Rz(-90) @ Rx(90 - 16)
    o = D.nguon('troi-doi', 'AREA', M, 60., (.46, .66, 1.), 'nen', shape='RECTANGLE', size=9.5, size_y=1.6)
    o.visible_camera = o.visible_glossy = False
    D.nguon('an-toan-roi', 'POINT', Tr(2.75, -7.86, 2.95), 60., (1., .60, .30), 'nen', shadow_soft_size=.05)


def den_treo():
    nhom('tran')
    z = 3.66 - .062
    for i, (x, y, dich, k) in enumerate(((-1.85, .55, (.1, 2.2, 1.), 1.0), (1.55, 2.05, (.3, 1.6, .6), .92), (2.35, -1.3, (.6, 1.5, .8), 1.05))):
        xo, ng = huong_toi((x, y, z - .2), dich)
        D.dau_fresnel(f'den-treo-{i}', Tr(x, y, z) @ Rz(xo), ng, k, None, 0, 3200, treo=True, canh=(48, 52, 30, 34), son=('#26292C', '#2B2D2C', '#232629')[i])


def nhom_den():
    vl = bpy.context.view_layer
    for n in NHOM:
        if n not in vl.lightgroups:
            vl.lightgroups.add(name=n)
    for o in bpy.data.objects:
        if 'den' in o:
            o.lightgroup = o['den']
    w = bpy.data.worlds.new('toi')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    bpy.context.scene.world = w
    w.lightgroup = 'nen'


CAC = {'phong': P.dung_phong, 'g1': goc_1, 'g2': goc_2, 'g3': goc_3, 'g4': goc_4, 'g5': goc_5, 'treo': den_treo, 'nen': anh_nen}


def dung_canh(bo=None):
    import time
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cong_cu.GOC.clear()
    V._kho.clear()
    for t, f in CAC.items():
        if bo is None or t in bo:
            a = time.time()
            f()
            print(f'  {t}: {time.time() - a:.1f}s', flush=True)
    TRAM_HIEN[0] = None
    nhom_den()
    bpy.context.view_layer.update()


def thong_ke():
    dg = {}
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.calc_loop_triangles()
            dg.setdefault(o.get('tram'), [0, 0, set()])
            q = dg[o.get('tram')]
            q[0] += len(o.data.loop_triangles)
            q[1] += 1
            q[2].add(o.data.name)
    for k, v in dg.items():
        print(f'  {k}: {v[0]} tam giác, {v[1]} vật, {len(v[2])} lưới')


if __name__ == '__main__':
    import sys
    dung_canh(sys.argv[1:] or None)
    thong_ke()
