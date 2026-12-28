"""Bentuk wajah 2D Kunti Baddie (x,z relatif pusat kepala, meter) untuk cat makeup dan mesh.
Versi 2 (ref. makeup IG/Douyin): mata almond fox-eye (sudut luar naik), alis tebal tegas dengan
lengkung di 2/3, bibir penuh overline dengan cupid's bow jelas dan sudut netral (pouty)."""
import math


def eye(s):                       # s 0 (dalam) .. 1 (luar) -> x, z_atas, z_bawah
    x = .024 + .086 * s
    b = -.008 + .010 * s + .004 * s ** 3          # sudut luar naik (fox/siren eye)
    return x, b + .027 * max(0, math.sin(math.pi * s ** .85)) ** .75, b - .010 * max(0, math.sin(math.pi * s ** 1.15))


def brow(s):                      # garis tengah alis tebal; puncak lengkung di s~.68
    x = .020 + .104 * s
    z = .056 + .021 * math.sin(math.pi / 2 * min(1, s / .68)) - .017 * max(0, (s - .68) / .32) ** 1.5
    w = .0060 * (1 - .80 * (max(0, s - .45) / .55) ** 1.3) * min(1, .72 + s * 3.5)
    return x, z, w


LIP_Z = -.100


def lip(s, wide=0., open_=0.):    # s -1..1 -> x, atas luar, tengah-atas, tengah-bawah, bawah luar
    w = .041 + .030 * wide
    x = w * s
    a = abs(s)
    curl = (.022 * wide - .0006) * a ** 2.2         # sudut hampir netral (pouty, bukan cemberut)
    c = LIP_Z + curl
    bow = .0205 * (1 - a ** 2.0) * (1 - .26 * math.exp(-(a / .13) ** 2)) * (1 - .35 * wide)   # overline + cupid's bow
    low = .0265 * (1 - a ** 2.3) * (1 - .30 * wide)
    o = (open_ * .042 + wide * .019) * (1 - a ** 2)
    return x, c + bow + o * .15, c + o * .15, c - o * .85, c - low - o * .85
