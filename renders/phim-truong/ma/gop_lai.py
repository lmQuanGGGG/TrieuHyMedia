# -*- coding: utf-8 -*-
"""Cộng lại các lớp từ sáu nhóm đèn đã giữ (npz) mà không phải dựng lại, dùng khi đổi E hoặc KHUECH trong dung.py.
  python gop_lai.py <thư-mục-npz> <thư-mục-out/views> [d-00 d-01 ...]"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dung, duong_may as DM

kho, ra = sys.argv[1:3]
for f in sorted(glob.glob(os.path.join(kho, '*.npz'))):
    n = os.path.basename(f)[:-4]
    if n.endswith('.tam') or (sys.argv[3:] and n not in sys.argv[3:]):
        continue
    i = int(n.split('-')[1])
    lop = (DM.DU, ()) if n.startswith('fill') else DM.LOP[i]
    dung.giao(dung.doc_nhom(f), lop, os.path.join(ra, n), 90, 1 + len(n) + i)
    print(n, 'lớp a' + (' và b' if lop[1] else ''), flush=True)
