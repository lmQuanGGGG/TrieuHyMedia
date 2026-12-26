# -*- coding: utf-8 -*-
"""Vị trí từng phím của bàn phím mỏng cỡ đủ (mm, gốc góc trước trái của vùng phím). Dùng chung cho khối và ảnh chữ trên phím."""
U = 18.7
KHE = 2.9                    # khe giữa hai phím
RONG, SAU = 22.5 * U, 5 * U + 11.6


def phim():
    """Danh sách (chữ, x, y, rộng, sâu) của từng phím."""
    ra = []
    def hang(y, ds, x=0., cao=U):
        for c in ds:
            t, w = (c, 1.) if isinstance(c, str) else c
            if t is not None:
                ra.append((t, x * U + KHE / 2, y + KHE / 2, w * U - KHE, cao - KHE))
            x += w
    f = 5 * U
    hang(f, ['Esc', (None, .5), 'F1', 'F2', 'F3', 'F4', (None, .25), 'F5', 'F6', 'F7', 'F8', (None, .25), 'F9', 'F10', 'F11', 'F12', 'Del'], cao=11.6)
    hang(f, ['', '', ''], 15.25, 11.6)
    hang(f, ['', '', '', ''], 18.5, 11.6)
    hang(4 * U, ['`', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', ('Back', 2.)])
    hang(3 * U, [('Tab', 1.5), *'QWERTYUIOP', '[', ']', ('\\', 1.5)])
    hang(2 * U, [('Caps', 1.75), *'ASDFGHJKL', ';', "'", ('Enter', 2.25)])
    hang(1 * U, [('Shift', 2.25), *'ZXCVBNM', ',', '.', '/', ('Shift', 2.75)])
    hang(0, [('Ctrl', 1.25), ('', 1.25), ('Alt', 1.25), ('', 6.25), ('Alt', 1.25), ('', 1.25), ('', 1.25), ('Ctrl', 1.25)])
    hang(4 * U, ['Ins', 'Home', 'PgUp'], 15.25)
    hang(3 * U, ['Del', 'End', 'PgDn'], 15.25)
    hang(1 * U, ['\u2191'], 16.25)
    hang(0, ['\u2190', '\u2193', '\u2192'], 15.25)
    hang(4 * U, ['Num', '/', '*', '-'], 18.5)
    hang(3 * U, ['7', '8', '9'], 18.5)
    hang(2 * U, ['4', '5', '6'], 18.5)
    hang(1 * U, ['1', '2', '3'], 18.5)
    hang(0, [('0', 2.), '.'], 18.5)
    ra.append(('+', 21.5 * U + KHE / 2, 2 * U + KHE / 2, U - KHE, 2 * U - KHE))
    ra.append(('Enter', 21.5 * U + KHE / 2, KHE / 2, U - KHE, 2 * U - KHE))
    return ra
