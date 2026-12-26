# -*- coding: utf-8 -*-
"""Làm lại preview/ từ khung đã giao: thu còn nửa cỡ, giữ alpha.   python xem_truoc.py"""
import os

from PIL import Image

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for bo, ks in (("ngang", (0, 20, 40, 52, 75, 81, 90)), ("doc", (0, 24, 46, 75))):
    for k in ks:
        p = os.path.join(GOC, "out", bo, f"{k:03d}.webp")
        if not os.path.exists(p):
            print("chưa có", p); continue
        im = Image.open(p); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        r = os.path.join(GOC, "preview", f"{bo}-{k:03d}.webp"); im.save(r + ".tam", "WEBP", quality=80, method=6); os.replace(r + ".tam", r)
