# -*- coding: utf-8 -*-
"""Dựng hình thật ở vài chỗ nằm GIỮA hai mốc để out/check.py đối chiếu: ghi out/check/that-*.webp và out/check/that.json.
  TEX=... EXR=... python dung_that.py [tiến-độ ...]          mặc định 0.15 0.25 0.50 0.585 0.745 0.93; khung dọc thì ghi m0.585
Chỗ đứng và điểm nhìn lấy trên đường cong nối mốc (kiem_duong.don_dieu); trạng thái đèn là đèn đang sáng ở đoạn đó."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import canh, dung, duong_may as DM
from kiem_duong import don_dieu

O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'check')
os.makedirs(O, exist_ok=True)
CO, MAU = tuple(int(x) for x in os.environ.get('CO', '960x600').split('x')), int(os.environ.get('MAU', 64))


def cho(p, bo='d'):
    moc = {'d': DM.D, 'm': DM.M}[bo]
    i = max(k for k in range(12) if DM.P[k] <= p)
    e = don_dieu(DM.P, [m[0] for m in moc], np.array([p]))[0]
    l = don_dieu(DM.P, [m[1] for m in moc], np.array([p]))[0]
    return dict(name=f'{bo}-{p:.3f}', set=bo, p=p, giua=f'{i:02d}-{i + 1:02d}', eye=[round(float(x), 4) for x in e], look=[round(float(x), 4) for x in l], fovX=DM.FOV[bo],
                lamps=list(DM.LOP[i + 1][0]), file=f'that-{bo}-{p:.3f}.webp')


if __name__ == '__main__':
    ds = [cho(float(a.lstrip('dm')), 'm' if a[0] == 'm' else 'd') for a in sys.argv[1:]] or [cho(p) for p in (.15, .25, .50, .585, .745, .93)]
    canh.dung_canh()
    dung.cai_dat(*CO, MAU, .01, 2)
    sc = bpy.context.scene
    r = sc.render
    tam = os.environ.get('EXR', '/tmp')
    xong = []
    for c in ds:
        t = time.time()
        r.resolution_x, r.resolution_y = CO if c['set'] == 'd' else (CO[1] * 9 // 10, CO[0])                 # khung dọc 9:16
        dung.may(c['eye'], c['look'], c['fovX'])
        f = os.path.join(tam, f"that-{c['p']:.3f}.{os.getpid()}.exr")
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        L = dung.khu_hat(dung.doc_exr(f))
        os.remove(f)
        dung.luu(dung.ma_hoa(dung.cong(L, c['lamps'])), os.path.join(O, c['file']), 92)
        xong.append(c)
        j = os.path.join(O, 'that.json')
        cu = [x for x in (json.load(open(j)) if os.path.exists(j) else []) if x['name'] not in {y['name'] for y in xong}]
        json.dump(sorted(cu + xong, key=lambda x: (x['set'], x['p'])), open(j + '.tam', 'w'), ensure_ascii=False, indent=0)
        os.replace(j + '.tam', j)
        print(c['name'], f'{time.time() - t:.0f}s', flush=True)
