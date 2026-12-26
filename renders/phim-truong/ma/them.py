# -*- coding: utf-8 -*-
"""Cộng thêm hình ở trạng thái đèn khác cho những góc va.json gọi tên: views/<góc>-s<k>.webp, k = số đèn đang sáng (0 là chỉ có ánh nền).
  python them.py <thư-mục-npz>[,<thư-mục-npz>...] <thư-mục-out/views> [góc ...]
Lấy từ sáu nhóm đèn đã giữ lúc dựng nên không phải dựng lại; cùng mức phơi sáng, cùng cách mã hoá như lớp a."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dung, duong_may as DM

kho, ra = sys.argv[1].split(','), sys.argv[2]
DS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'va.json')))['them']
for f in os.listdir(ra):                                                 # hình cộng thêm mà va.json không còn gọi tên thì bỏ
    if re.fullmatch(r'(d|m|fill)-\d\d-s\d\.webp', f) and [f.rsplit('-', 1)[0], int(f[-6])] not in DS:
        os.remove(os.path.join(ra, f))
        print('bỏ', f)
for n, k in DS:
    if sys.argv[3:] and n not in sys.argv[3:]:
        continue
    f = next((f for f in (os.path.join(d, n + '.npz') for d in kho) if os.path.exists(f)), None)
    if f:
        dung.luu(dung.ma_hoa(dung.cong(dung.doc_nhom(f), DM.DU[:k + 1]), 900 + k), os.path.join(ra, f'{n}-s{k}.webp'), 90)
    print(n, f's{k}', 'xong' if f else 'chưa có npz', flush=True)
