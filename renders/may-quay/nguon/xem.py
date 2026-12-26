# -*- coding: utf-8 -*-
"""Xem nhanh: python xem.py ra.png a.exr [b.exr ...] [--phoi 1.0] [--cot 2] [--nen] """
import sys
import numpy as np
from PIL import Image
from mau import cham, doc
arg = sys.argv[1:]; phoi, cot = 1.0, 0
while "--phoi" in arg:
    i = arg.index("--phoi"); phoi = float(arg[i + 1]); del arg[i:i + 2]
while "--cot" in arg:
    i = arg.index("--cot"); cot = int(arg[i + 1]); del arg[i:i + 2]
ims = []
for f in arg[1:]:
    a = doc(f)
    v = cham(a[..., :3], phoi)
    if a.shape[2] == 4:
        h, w = v.shape[:2]; o = (np.indices((h, w)).sum(0) // 8 % 2)[..., None] * 0.25 + 0.55
        v = v + (1 - np.clip(a[..., 3:], 0, 1)) * o * np.array([1.0, 0.4, 0.9])
    ims.append((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8))
cot = cot or min(len(ims), 2)
h, w = ims[0].shape[:2]; hang = (len(ims) + cot - 1) // cot
T = np.zeros((h * hang, w * cot, 3), np.uint8)
for i, im in enumerate(ims):
    T[i // cot * h:i // cot * h + h, i % cot * w:i % cot * w + w] = im
Image.fromarray(T).save(arg[0])
