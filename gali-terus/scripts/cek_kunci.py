"""Uji kunci_vo: adegan dipasang TERBUKA dulu, lalu kunci_vo harus menutupnya sampai kata punchline.
blender -b --factory-startup -P cek_kunci.py -- <adegan...> -> qa/kunci_<adegan>_{a,b,c}.png (1 frame sebelum kata, tengah, selesai)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); argv = sys.argv; daftar = [a for a in argv[argv.index("--")+1:] if a[0] != "-"]; sys.argv = argv[:argv.index("--")+1]
import qa_adegan as Q, waktu_vo as W
from gt_api import *  # noqa
def uji(nm, cams, fn):
    fn(1); mulai, akhir = W.ADEGAN[nm]; kunci_vo(nm, mulai); S = bpy.context.scene; S.render.fps = 60; S.render.resolution_percentage = 60
    fr = lambda t: round((t-mulai)*60)+1; t0 = W.KATA[nm][1]; salah = []
    for root, k, a, b, t, d in W.KUNCI[nm]:
        for f in sorted({*range(1, fr(akhir)+1, 45), fr(t)-1, fr(t), *range(fr(t)+1, fr(t+d)+2, 4), fr(t+d), fr(t+d)+1, fr(akhir)}):
            S.frame_set(f); v = O(root)[k]
            if f <= fr(t) and abs(v-a) > 1e-4: salah.append(f"{k} bocor f{f}={v:.3f}"); break
            if f >= max(fr(t)+1, fr(t+d)) and abs(v-b) > 1e-4: salah.append(f"{k} belum penuh f{f}={v:.3f}"); break
            if not min(a, b)-1e-4 <= v <= max(a, b)+1e-4: salah.append(f"{k} melewati batas"); break
    utama = [x for x in W.KUNCI[nm] if x[1] in ("reveal", "samar")][0]
    print(f"KUNCI {nm}: {'OK' if not salah else salah} kata={W.KATA[nm][0]}@{t0} frame={fr(t0)} tahan={akhir-utama[4]-utama[5]:.2f}s", flush=True)
    if "--tanpa-render" in argv: return
    loc, tgt, lens = cams[2]; c = bpy.data.cameras.new("c"); c.lens, c.clip_start = lens, .02; o = bpy.data.objects.new("c", c); S.collection.objects.link(o); o.location, o.rotation_euler = loc, (Q.V(tgt)-Q.V(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = o
    for h, f in zip("abc", (fr(t0)-1, fr(t0+utama[5]/2), min(fr(akhir)-1, fr(t0+.6)))):
        S.frame_set(f); S.render.filepath = str(ROOT/"qa"/f"kunci_{nm}_{h}.png"); bpy.ops.render.render(write_still=True)
Q.tahap = uji
for a in daftar: getattr(Q, a)()
