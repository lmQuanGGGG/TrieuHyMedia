# -*- coding: utf-8 -*-
"""Ghép cả ngôi nhà thành một cảnh."""
import nha_vo as V, nha_do, nha_san, nha_ngoai, den
from canh import Canh
def dung_canh(den_=True):
    C = Canh(); nha_san.BONG.clear()
    for f in (V.san_ngoai, V.vo_quan, V.cua_quan, V.mai_cafe, V.vo_van_phong, V.cua_luoi, V.vach_kinh, V.vo_tang_tren, V.kinh_tang_tren, V.mai_tren, nha_do.quan, nha_do.van_phong, nha_do.tang_tren, nha_san.san, nha_ngoai.ngoai): f(C)
    if den_: den.dat_den(C)
    return C
