# -*- coding: utf-8 -*-
"""Ghi lại hình từ kho cộng dồn, không dựng thêm.  python ghi_lai.py <kho> <out/views> <rộng> <cao> d-00 d-01 …"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dung, canh
kho, ra, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
for ten in sys.argv[5:]:
    d = os.path.join(ra, ten + '.webp'); m, n = dung.gop(kho, ten, d, (w, h), dung.E0, 89); print('%s %dx%d  %d lượt %d mẫu  %d KB' % (ten, w, h, n, m, os.path.getsize(d) // 1024), flush=True)
