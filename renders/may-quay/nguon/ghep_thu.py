# -*- coding: utf-8 -*-
"""Tấm xem thử: đặt các khung WebP lên ảnh đội (như trang web sẽ làm). python ghep_thu.py ra.png cot rong a.webp ..."""
import os, sys
from PIL import Image
ra, cot, rong = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [f for f in sys.argv[4:] if os.path.exists(f)]
goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
nen = Image.open(os.path.join(goc, "public/home/team-briefing.jpg")).convert("RGB")
ims = [Image.open(f).convert("RGBA") for f in fs]
W, H = ims[0].size; h = round(rong * H / W)
t = max(rong / nen.width, h / nen.height); b0 = nen.resize((round(nen.width * t + .5), round(nen.height * t + .5)))
x = (b0.width - rong) // 2; b0 = b0.crop((x, 0, x + rong, h))
T = Image.new("RGB", (cot * rong, -(-len(ims) // cot) * h))
for i, im in enumerate(ims):
    im = im.resize((rong, h), Image.LANCZOS); b = b0.copy(); b.paste(im, (0, 0), im); T.paste(b, (i % cot * rong, i // cot * h))
T.save(ra)
