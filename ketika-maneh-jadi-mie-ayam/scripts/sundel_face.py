"""Bentuk wajah 2D bersama (x,z relatif pusat kepala, meter) untuk cat makeup dan mesh."""
import math
def eye(s):                       # s 0 (dalam) .. 1 (luar) -> x, z_atas, z_bawah
    x=.026+.082*s; b=-.011+.017*s
    return x, b+.029*max(0,math.sin(math.pi*s**.85))**.75, b-.012*max(0,math.sin(math.pi*s**1.15))
def brow(s):                      # garis tengah alis, tebal
    x=.020+.105*s
    z=.043+.031*math.sin(math.pi*(s*.74)**1.25)
    return x,z,.0075*(1-.82*s**1.8)*(min(1,.55+s*3))
LIP_Z=-.100
def lip(s,wide=0.,open_=0.):      # s -1..1 -> x, atas luar, tengah-atas, tengah-bawah, bawah luar
    w=.041+.026*wide; x=w*s; a=abs(s)
    smirk=.004*(s*.5+.5)**2*2*(1-wide); curl=(.020*wide+.002)*a**2.2
    c=LIP_Z+curl+smirk
    bow=.0155*(1-a**2.2)*(1-.28*math.exp(-(a/.13)**2))*(1-.35*wide)
    low=.0185*(1-a**2.4)*(1-.30*wide)
    o=(open_*.040+wide*.017)*(1-a**2)
    return x,c+bow+o*.15,c+o*.15,c-o*.85,c-low-o*.85
