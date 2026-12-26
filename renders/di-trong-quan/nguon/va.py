# -*- coding: utf-8 -*-
"""Vá ô nhỏ trong kho cộng dồn sau khi sửa vật liệu, khỏi dựng lại cả hình.
python va.py <kho> <hạt> <mẫu> <luồng> d-05:55,1090,375,1320 …   (ô x0,y0,x1,y1 theo điểm ảnh của bản trong kho; mép ô hoà 8 điểm)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import canh, duong, nha
kho, hat, mau, luong = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); C = nha.dung_canh(); C.lap(); C.troi()
for muc in sys.argv[5:]:
    ten, o = muc.split(':'); x0, y0, x1, y1 = map(int, o.split(',')); f = os.path.join(kho, '%s.h%d.npz' % (ten, hat)); z = np.load(f); A = z['c'].astype(np.float32); H, W = A.shape[:2]; x1 = min(x1, W); y1 = min(y1, H)
    if ten.startswith('that-'): bo, p = ten.split('-')[1:]; e, l = duong.tai(bo, int(p) / 1000); fx = duong.FOV_D if bo == 'd' else duong.FOV_M
    else: bo, i = ten.split('-'); e, l, fx = duong.hinh(bo, int(i))
    canh.cai_dat(W, H, mau, .03, luong, 12); bpy.context.scene.cycles.seed = hat; tam = '%s/va-%s.%d.exr' % (kho, ten, os.getpid())
    c = canh.dung_tuyen_tinh(e, l, fx, tam, ((x0 + .5) / W, (y0 + .5) / H, (x1 + .5) / W, (y1 + .5) / H) if x1 < W and y1 < H else ((x0 + .5) / W, (y0 + .5) / H, x1 / W if x1 == W else (x1 + .5) / W, y1 / H if y1 == H else (y1 + .5) / H)); os.remove(tam)
    h, w = c.shape[:2]; s = np.sqrt(np.minimum(A, 4)); m = np.sqrt(np.minimum(c, 4)); tot = None      # dò lệch điểm ảnh: ô mới phải khít ô cũ
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            a, b = y0 + dy, x0 + dx
            if a < 0 or b < 0 or a + h > H or b + w > W: continue
            d = np.abs(s[a:a + h, b:b + w] - m).mean()
            if tot is None or d < tot[0]: tot = (d, a, b)
    d, a, b = tot; v = np.ones((h, w), np.float32); r = np.arange(1, 9) / 9.
    if a > 0: v[:8] *= r[:, None]
    if a + h < H: v[-8:] *= r[::-1, None]
    if b > 0: v[:, :8] *= r
    if b + w < W: v[:, -8:] *= r[::-1]
    A[a:a + h, b:b + w] += v[..., None] * (c - A[a:a + h, b:b + w]); np.savez(f + '.tam.npz', **{k: z[k] for k in z.files if k != 'c'}, c=np.minimum(A, 60000).astype(np.float16)); os.replace(f + '.tam.npz', f)
    print('%s ô %dx%d đặt ở (%d,%d), xin (%d,%d), lệch nền %.4f' % (ten, w, h, b, a, x0, y0, d), flush=True)
