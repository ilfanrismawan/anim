"""Lapisan animasi di atas blocking: scenes/blocking/Sxx_blocking.blend -> scenes/anim/Sxx_anim.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_anim.py -- [S01 S05 ...]
Blocking tidak diubah. Semua gerak di sini diturunkan dari jalur yang sudah terkunci ke VO:
- siklus lari/jalan: fase langkah dari jarak tempuh root (kaki tidak meluncur), amplitudo ikut kecepatan
- napas idle + gerak kepala kecil saat diam
- ban/drum stum menggelinding sesuai jarak tempuh, asap knalpot saat jalan
- kedip otomatis (hanya kalau blink belum dikunci), rambut/rok/mi/jubah/angin bergoyang
- kamera handheld halus (noise kecil di rotasi)
- akting wajah per kata VO (tabel FACE), transisi pose S14 Lari->Peluk (TRANS), drum copot S09
Cek arah: tokoh yang berlari mundur (hadap berlawanan arah gerak) dicetak sebagai PERINGATAN."""
import math
import random
import sys
from pathlib import Path
import bpy
from bpy_extras.anim_utils import action_ensure_channelbag_for_slot, action_get_channelbag_for_slot
from mathutils import Euler, Matrix, Quaternion, Vector as V

P = Path(__file__).resolve().parents[1]
SRC, OUT = P / "scenes" / "blocking", P / "scenes" / "anim"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SEL = [a for a in args if a.startswith("S")] or [f"S{i:02d}" for i in range(1, 18)]
TAU = 2 * math.pi


def ss(a, b, x):
    t = min(1., max(0., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fcs(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    cb = action_get_channelbag_for_slot(ad.action, ad.action_slot) if ad.action_slot else None
    return list(cb.fcurves) if cb else []


def basis(o, f):
    """matrix_basis objek di frame f dari f-curve (tanpa depsgraph, cepat)."""
    loc, rot, sc = V(o.location), list(o.rotation_euler), V(o.scale)
    for fc in fcs(o):
        v = fc.evaluate(f)
        if fc.data_path == "location":
            loc[fc.array_index] = v
        elif fc.data_path == "rotation_euler":
            rot[fc.array_index] = v
        elif fc.data_path == "scale":
            sc[fc.array_index] = v
    return Matrix.LocRotScale(loc, Euler(rot, o.rotation_euler.order), sc)


def world(o, f):
    m = basis(o, f)
    while o.parent:
        m = o.matrix_parent_inverse @ m
        o = o.parent
        m = basis(o, f) @ m
    return m


def prop_keyed(o, k):
    return any(fc.data_path == f'["{k}"]' for fc in fcs(o))


def write(o, path, idx, pts):
    """tulis kunci (frame, nilai) langsung ke f-curve aksi aktif objek (ganti kunci lama)."""
    ad = o.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(o.name + "_ANIM")
    if not ad.action_slot:
        ad.action_slot = ad.action.slots.new(o.id_type, o.name)
    cb = action_ensure_channelbag_for_slot(ad.action, ad.action_slot)
    fc = cb.fcurves.find(path, index=idx) or cb.fcurves.new(path, index=idx)
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set("co", [c for p in pts for c in p])
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    return fc


def track(o, fr):
    """posisi dunia, jarak horizontal per frame, kecepatan (m/dtk) yang dihaluskan."""
    pos = [world(o, f).translation for f in fr]
    ds = [0.] + [(pos[i].xy - pos[i - 1].xy).length for i in range(1, len(pos))]
    for i in range(1, len(ds)):                      # loncatan > 0,5 m dalam 1 frame = cut, bukan gerak
        if ds[i] > .5:
            ds[i] = 0.
    sp = []
    for i in range(len(ds)):
        w = ds[max(0, i - 7):i + 8]
        sp.append(sum(w) / len(w) * 60)
    return pos, ds, sp


# ================================================================ tokoh
GAIT = dict(run=dict(stride=.95, fmax=2.8, thigh=42, shin=62, arm=38, fore=35, bob=.035, twist=7),
            walk=dict(stride=.60, fmax=1.9, thigh=22, shin=28, arm=18, fore=12, bob=.015, twist=4),
            float=dict(stride=.55, fmax=1.6, thigh=12, shin=0, arm=10, fore=6, bob=.02, twist=3))


def axis_local(rig, bn, ax=V((1, 0, 0))):
    return (rig.data.bones[bn].matrix_local.to_3x3().inverted() @ ax).normalized()


def base_quat(rig, bn):
    q = Quaternion((1, 0, 0, 0))
    for fc in fcs(rig):
        if fc.data_path == f'pose.bones["{bn}"].rotation_quaternion':
            q[fc.array_index] = fc.keyframe_points[0].co.y if fc.keyframe_points else q[fc.array_index]
    return q


def animate_rig(rig, fr, rnd, log):
    act = rig.animation_data.action if rig.animation_data else None
    if act is None:
        return
    name = act.name
    new = act.copy()                                 # salinan per rig: aksi pose dipakai bersama antar-scene/rig
    new.name = "ANIM_" + rig.name
    slot = rig.animation_data.action_slot
    rig.animation_data.action = new
    if slot and not rig.animation_data.action_slot:
        rig.animation_data.action_slot = new.slots[0]
    B = rig.data.bones
    legs = "thigh.L" in B
    skirt = not legs and "leg.L" in B
    kind = "run" if "Lari" in name else ("float" if skirt else "walk")
    G = GAIT[kind]
    pos, ds, sp = track(rig, fr)
    sc = max(world(rig, f).to_scale().z for f in fr[::10] + [fr[-1]])
    if sc < .05:
        return
    # cek arah: depan tokoh = -Y lokal
    for i in range(0, len(fr), 30):
        if sp[i] > .4 and i + 1 < len(fr):
            fwd = (world(rig, fr[i]).to_3x3() @ V((0, -1, 0))).xy.normalized()
            vel = (pos[min(i + 5, len(pos) - 1)].xy - pos[max(i - 5, 0)].xy)
            if vel.length > 1e-4 and fwd.dot(vel.normalized()) < -.3:
                log.append(f"PERINGATAN {rig.name} ({name}) bergerak mundur di frame {fr[i]} (hadap {tuple(round(x, 2) for x in fwd)})")
                break
    ph, phs, amps = rnd.random() * TAU, [], []
    for i in range(len(fr)):
        a = ss(.08 * sc, .5 * sc, sp[i])
        ph += TAU * min(ds[i] / (G["stride"] * sc), G["fmax"] / 60)
        phs.append(ph)
        amps.append(a)
    if max(amps) < .05:
        kind = "idle"
    step = 2 if kind != "idle" else 6
    idx = list(range(0, len(fr), step))
    if idx[-1] != len(fr) - 1:
        idx.append(len(fr) - 1)
    br_ph, hd_ph = rnd.random() * TAU, rnd.random() * TAU

    def rot_keys(bn, fn, ax=V((1, 0, 0)), blend_base=True):
        if bn not in B:
            return
        q0, axl = base_quat(rig, bn), axis_local(rig, bn, ax)
        out = [[], [], [], []]
        for i in idx:
            ang = fn(i)
            q = q0 @ Quaternion(axl, math.radians(ang)) if blend_base else Quaternion(axl, math.radians(ang))
            for c in range(4):
                out[c].append((fr[i], q[c]))
        for c in range(4):
            write(rig, f'pose.bones["{bn}"].rotation_quaternion', c, out[c])

    def legq(bn, side):
        """kaki: saat bergerak, pose dasar diganti siklus (slerp oleh amplitudo)."""
        if bn not in B:
            return
        q0, axl = base_quat(rig, bn), axis_local(rig, bn)
        out = [[], [], [], []]
        for i in idx:
            p = phs[i] + (math.pi if side == "R" else 0)
            if bn.startswith(("thigh", "leg")):
                ang = -G["thigh"] * math.sin(p)
            elif bn.startswith("shin"):
                ang = 8 + G["shin"] * max(0., math.cos(p)) ** 1.5
            else:
                ang = -.35 * (8 + G["shin"] * max(0., math.cos(p)) ** 1.5) + 10 * math.sin(p)
            q = q0.slerp(Quaternion(axl, math.radians(ang)), amps[i])
            for c in range(4):
                out[c].append((fr[i], q[c]))
        for c in range(4):
            write(rig, f'pose.bones["{bn}"].rotation_quaternion', c, out[c])

    if kind != "idle":
        for s in "LR":
            for bn in ("thigh", "shin", "foot", "leg"):
                legq(f"{bn}.{s}", s)
            sg = 1 if s == "L" else -1
            rot_keys(f"upperarm.{s}", lambda i, s=s: amps[i] * G["arm"] * math.sin(phs[i] + (math.pi if s == "R" else 0)))
            rot_keys(f"forearm.{s}", lambda i: -amps[i] * G["fore"] * (.6 + .4 * abs(math.sin(phs[i]))))
        rot_keys("chest", lambda i: amps[i] * G["twist"] * math.sin(phs[i]) + (1 - amps[i]) * 1.4 * math.sin(fr[i] / 60 * TAU / 3.6 + br_ph),
                 V((0, 0, 1)))
        rot_keys("head", lambda i: -amps[i] * G["twist"] * .6 * math.sin(phs[i]) + (1 - amps[i]) * 2.2 * math.sin(fr[i] / 60 * TAU / 5.3 + hd_ph),
                 V((0, 0, 1)))
        if "pelvis" in B:                            # naik-turun badan: 2x per siklus
            yl = (B["pelvis"].matrix_local.to_3x3().inverted() @ V((0, 0, 1))).normalized()
            for c in range(3):
                write(rig, 'pose.bones["pelvis"].location', c,
                      [(fr[i], yl[c] * amps[i] * G["bob"] * (abs(math.cos(phs[i])) - .5) * 2) for i in idx])
    else:                                            # diam: napas + kepala melirik pelan
        rot_keys("chest", lambda i: 1.5 * math.sin(fr[i] / 60 * TAU / 3.6 + br_ph))
        rot_keys("head", lambda i: 2.5 * math.sin(fr[i] / 60 * TAU / 5.3 + hd_ph) + 1.2 * math.sin(fr[i] / 60 * TAU / 2.3 + hd_ph * 2),
                 V((0, 0, 1)))
    log.append(f"RIG {rig.name} {name} -> {kind} (v maks {max(sp):.1f} m/dtk)")


def blinks(o, key, fr, rnd):
    if key not in o.keys() or prop_keyed(o, key):
        return False
    r0 = float(o[key])                               # kelopak istirahat desain tokoh (maneh 0,18), bukan 0
    pts, f = [(fr[0], r0)], fr[0] + rnd.randint(20, 90)
    while f + 10 < fr[-1]:
        pts += [(f, r0), (f + 3, 1.), (f + 5, 1.), (f + 10, r0)]
        f += rnd.randint(130, 260) if rnd.random() > .15 else 22     # kadang kedip dobel
    pts.append((fr[-1], r0))
    write(o, f'["{key}"]', 0, pts)
    return True


def sway(o, key, fr, rnd, per=2.6, amp=.6):
    if key not in o.keys() or prop_keyed(o, key):
        return False
    try:
        lo = o.id_properties_ui(key).as_dict().get("min", 0.)
    except Exception:
        lo = 0.
    ph = rnd.random() * TAU
    mid = 0. if lo < 0 else .5
    a = amp if lo < 0 else amp * .5
    write(o, f'["{key}"]', 0, [(f, mid + a * math.sin(f / 60 * TAU / per + ph) + a * .3 * math.sin(f / 60 * TAU / (per * .43) + ph * 3))
                              for f in fr[::5]])
    return True


# ================================================================ akting wajah per kata
# VO bukan suara maneh (narator POV orang ke-2), jadi bukan lip-sync: ekspresi reaksi yang jatuh di kata kunci VO.
# Waktu kata = Whisper vo1 (VO asli) + geser -0,088 dtk setelah 13,39 dtk (celah "ke-ul" dirapatkan, vo1_keul_rapat.wav).
# Kalau VO diganti (pickup "camping"), jalankan ulang Whisper dan sesuaikan SHIFT; kunci ikut otomatis karena dipanggil per kata.
VOA = P / "postproduction" / "vo_alignment"
SHIFT = [(13.39, -.088)]
WORDS = []
try:
    import json
    for w in json.load(open(VOA / "whisper_vo1.json", encoding="utf-8"))["words"]:
        t = w["start"] + sum(d for t0, d in SHIFT if w["start"] > t0)
        WORDS.append((w["word"].strip(" ,.!?").lower(), round(t * 60) + 1))
except Exception as e:                                # tanpa Whisper: akting wajah dilewati, sisanya jalan
    print("PERINGATAN whisper tidak terbaca:", e)

ROOTS = dict(MIE="MIE_Root", BAN="BANSTUM_Root", DAJJAL="DAJJAL_Root", KUNTI="KUNTI_Root", SUNDEL="SUNDEL_Root",
             ABEL="ABEL_Root", GEHU="GEHU_Root", KKJ="KKJ_Root")
# (tokoh, [(kapan, {prop: nilai})], opsi). kapan: int = frame relatif awal beat, "kata" = frame kata itu dalam beat,
# ("kata", geser). Nilai dicapai TEPAT di kata (transisi RAMP frame sebelumnya). pant = napas terengah di mulut (s.d. frame relatif).
RAMP = 7
FACE = {
    "S01": [("MIE", [(0, dict(worry=.8, mouth_open=.5, sweat=.6)),
                     ("kegugurin", dict(mouth_open=1, noodle_shock=1, look_y=-.6)),
                     ("hamil", dict(mouth_open=.6)),
                     ("bandstum", dict(look_y=-.35, noodle_shock=.6, sweat=1))], {})],
    "S02": [("MIE", [(0, dict(worry=.9, sweat=.8, mouth_open=.3)),
                     ("damkar", dict(mouth_open=.85, noodle_shock=.8)),
                     (("damkar", 14), dict(mouth_open=.55, sweat=1, worry=1)),       # disemprot meriam air
                     ("kalemin", dict(panic=.35, mouth_open=.12, worry=.55, noodle_shock=0)),
                     ("weh", dict(smile=.25))], {})],
    "S03": [("MIE", [(0, dict(worry=.8, sweat=.7, mouth_open=.2)),
                     ("camping", dict(noodle_shock=.6, mouth_open=.5)),
                     ("lumah", dict(noodle_shock=0, mouth_open=.2))], dict(pant=999)),
            ("ABEL", [(0, dict(smile=.4)), ("lumah", dict(smile=1, brow_up=1, mouth_open=.5)), ("gehu", dict(mouth_open=.15))], {}),
            ("GEHU", [(0, dict(smile=.5)), ("abel", dict(smile=1))], {})],
    "S04": [("MIE", [(0, dict(worry=.8, sweat=.9, mouth_open=.2)),
                     ("kunti", dict(noodle_shock=1, mouth_open=.9, panic=.6)),
                     ("cama", dict(noodle_shock=.4, mouth_open=.35)),
                     ("dajal", dict(frown=.9, worry=.3, panic=.2))], dict(pant=999)),
            ("KUNTI", [(0, dict(creepy_smile=.3)), ("kunti", dict(creepy_smile=1, mouth_open=.2)), ("sundel", dict(mouth_open=0))], {}),
            ("SUNDEL", [(0, dict(creepy_smile=.3)), ("sundel", dict(creepy_smile=1, mouth_open=.2)), ("lagi", dict(mouth_open=0))], {}),
            ("DAJJAL", [(0, dict(grin=.3)), ("bawa", dict(grin=1))], {})],
    "S05": [("MIE", [(0, dict(worry=.6, sweat=1, mouth_open=.3)),
                     ("mathbakh", dict(noodle_shock=.7, mouth_open=.6))], dict(pant=999)),],
    "S06": [("MIE", [(0, dict(worry=.6)),
                     ("diinjem", dict(frown=.7, worry=.3)),
                     ("ngegalei", dict(look_y=-.5)),
                     ("rata", dict(mouth_open=.45)),
                     ("beneran", dict(mouth_open=1, noodle_shock=1, frown=0, worry=1, look_y=-.2))], {}),
            ("DAJJAL", [(0, dict(grin=.3)), ("diinjem", dict(grin=1))], {})],
    "S07": [("MIE", [(0, dict(worry=.5)),
                     ("ngambek", dict(worry=.9, mouth_open=.3)),
                     ("berubah", dict(mouth_open=1, noodle_shock=1, look_y=.4))], {})],
    "S08": [("MIE", [(0, dict(panic=.6, worry=.8)),
                     ("alarm", dict(panic=1, mouth_open=.9, noodle_shock=1, sweat=1)),
                     ("dnd", dict(mouth_open=.5)),
                     ("padahal", dict(panic=.5, worry=1, mouth_open=.3, noodle_shock=.4)),
                     ("kemaren", dict(mouth_open=.8))], {})],
    "S09": [("MIE", [(0, dict(look_y=.9, mouth_open=1, noodle_shock=1, worry=.8))], {})],
    "S10": [("MIE", [(0, dict(worry=.7, sweat=.8, mouth_open=.2)),
                     ("juara", dict(mouth_open=1, noodle_shock=1)),
                     ("karung", dict(panic=1, mouth_open=.7))], dict(pant=999))],
    "S11": [("MIE", [(0, dict(panic=.7, worry=.9)),
                     ("nitipin", dict(mouth_open=.7)),
                     ("cilok", dict(noodle_shock=1, mouth_open=1))], {})],
    "S12": [("MIE", [(0, dict(worry=.5)),
                     ("terus", dict(mouth_open=1, noodle_shock=1)),
                     ("kostum", dict(mouth_open=.3, noodle_shock=.3, look_x=-.7)),
                     ("ngelawan", dict(look_x=.7)),
                     (("doom", 0), dict(look_x=0, worry=1))], {}),
            ("KKJ", [(0, dict(kkajhe_smile=0)), ("kostum", dict(kkajhe_smile=.8)),
                     ("ngelawan", dict(kkajhe_brow=1, kkajhe_smile=.3, kkajhe_mouth=.4))], {})],
    "S14": [("MIE", [(0, dict(worry=.9, sweat=.6, mouth_open=.2)),
                     ("kalo", dict(mouth_open=.35)),
                     ("cerika", dict(worry=1, frown=.8, mouth_open=.2, look_y=-.3, sweat=0)),
                     ("momok", dict(mouth_open=.45))], dict(pant="cerika"))],
    "S15": [("MIE", [(0, dict(worry=.7, sweat=.8, mouth_open=.2)),
                     ("gugur", dict(mouth_open=1, noodle_shock=1, worry=1)),
                     ("pertempuran", dict(mouth_open=.5, noodle_shock=.4))], dict(pant="kalo"))],
    "S16": [("MIE", [(0, dict(smile=.9, worry=0, mouth_open=0, panic=0)),
                     ("eut", dict(mouth_open=.35)), (("eut", 8), dict(mouth_open=.08)),
                     (("eut", 19), dict(mouth_open=.35)), ("samping", dict(mouth_open=0, smile=1))], {})],
    # S17 harus berakhir di wajah frame 1 S01 (loop): lega dulu, lalu panik lagi saat stum mulai nyelonong
    "S17": [("MIE", [(0, dict(panic=0, smile=.5, worry=.1, mouth_open=0)),
                     ("kemarin", dict(smile=.2)),
                     (-24, dict(panic=1, worry=.8, mouth_open=.5, sweat=.6, smile=0))], {})],
}


def word_frame(w, a, b, n=0):
    hits = [f for t, f in WORDS if a <= f <= b and t.startswith(w)]
    return hits[min(n, len(hits) - 1)] if hits else None


def face(sid, objs, fr):
    a, b = fr[0], fr[-1]
    log = []
    for who, keys, opt in FACE.get(sid, []):
        roots = [o for o in objs if o.name.split(".")[0] == ROOTS[who]]
        if not roots:
            continue
        tl = []
        for when, vals in keys:
            if isinstance(when, int):
                f = a + when if when >= 0 else b + when
            else:
                w, off = (when, 0) if isinstance(when, str) else when
                f = word_frame(w, a, b)
                if f is None:
                    log.append(f"PERINGATAN kata '{w}' tidak ada di {sid}")
                    continue
                f += off
            tl.append((max(a, min(b, f)), vals))
        tl.sort(key=lambda x: x[0])
        pant_end = opt.get("pant")
        if isinstance(pant_end, str):
            pant_end = word_frame(pant_end, a, b) or b
        elif pant_end is not None:
            pant_end = a + pant_end
        for o in roots:
            props = sorted({k for _, v in tl for k in v})
            for k in props:
                if k not in o.keys():
                    continue
                old = next((fc for fc in fcs(o) if fc.data_path == f'["{k}"]'), None)
                cur = old.evaluate(a) if old else float(o[k])
                pts = []
                for f, vals in tl:
                    if k not in vals:
                        continue
                    v = float(vals[k])
                    if f <= a + 1:
                        pts = [(a, v)]
                    else:
                        pts.append((max(a, f - RAMP), cur))
                        pts.append((f, v))
                    cur = v
                pts.append((b, cur))
                clean = []
                for p in pts:                         # frame naik tegas
                    if clean and p[0] <= clean[-1][0]:
                        clean[-1] = (clean[-1][0], p[1]) if p[0] == clean[-1][0] else clean[-1]
                        continue
                    clean.append(p)
                if k == "mouth_open" and pant_end:   # terengah: buka-tutup kecil 2,6 Hz di atas nilai dasar
                    fc_tmp = write(o, '["mouth_open"]', 0, clean)
                    base = [(f, fc_tmp.evaluate(f)) for f in range(a, b + 1, 3)]
                    clean = [(f, min(1., v + (.22 * (.5 + .5 * math.sin(f / 60 * TAU * 2.6))) * (1 - ss(pant_end - 10, pant_end, f)) * (1 - v)))
                             for f, v in base] + ([(b, base[-1][1])] if base[-1][0] != b else [])
                write(o, f'["{k}"]', 0, clean)
            log.append(f"WAJAH {o.name}: {len(tl)} kunci ({', '.join(props)})")
    return log


# ================================================================ transisi pose
def splice(o, path, idx, f_cut, pts):
    """pertahankan kunci sebelum f_cut, ganti sisanya dengan pts."""
    old = next((fc for fc in fcs(o) if fc.data_path == path and fc.array_index == idx), None)
    keep = [tuple(k.co) for k in old.keyframe_points if k.co.x < f_cut] if old else []
    return write(o, path, idx, keep + pts)


def hide_shift(objs, t, t2):
    """pindahkan kunci hide_render/hide_viewport di frame t ke t2 (semua objek)."""
    for o in objs:
        for fc in fcs(o):
            if fc.data_path in ("hide_render", "hide_viewport"):
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) == t:
                        k.co.x = t2
                        k.handle_left.x = k.handle_right.x = t2
                fc.update()


def trans_pose(S, src_rig, dst_rig, D=22, pre=8, log=None):
    """Lari -> Peluk: rig lama tetap tampil D frame lagi, root bergeser & berputar ke posisi rig baru, semua tulang
    berpindah halus ke pose rig baru; baru setelah itu rig baru menggantikan (pose identik, tak terlihat)."""
    sr, dr = src_rig.parent, dst_rig.parent
    hk = next((fc for fc in fcs(dr) if fc.data_path == "hide_render"), None)
    t = next(int(round(k.co.x)) for k in hk.keyframe_points if k.co.y < .5 and k.co.x > S.frame_start) if hk else None
    if t is None:
        return
    t2, t0 = t + D, t - pre
    hide_shift(S.objects, t, t2)
    # root: dari posisi lama ke posisi rig baru (lokasi + yaw), sedikit merunduk alami lewat ease
    for path, n in (("location", 3), ("rotation_euler", 3)):
        for i in range(n):
            fsrc = next((fc for fc in fcs(sr) if fc.data_path == path and fc.array_index == i), None)
            v0 = fsrc.evaluate(t0) if fsrc else getattr(sr, path)[i]
            fdst = next((fc for fc in fcs(dr) if fc.data_path == path and fc.array_index == i), None)
            v1 = fdst.evaluate(t2) if fdst else getattr(dr, path)[i]
            if path == "rotation_euler" and i == 2:   # putar lewat jalan terpendek
                v1 = v0 + (v1 - v0 + math.pi) % TAU - math.pi
            if abs(v1 - v0) < 1e-5 and not fsrc:
                continue
            splice(sr, path, i, t0 + 1, [(t0, v0), (t2, v1)])
    # tulang: semua kanal pose rig baru (nilai terevaluasi di t2, sudah termasuk napas idle)
    dst_fc = {(fc.data_path, fc.array_index): fc for fc in fcs(dst_rig) if fc.data_path.startswith("pose.bones")}
    src_fc = {(fc.data_path, fc.array_index): fc for fc in fcs(src_rig) if fc.data_path.startswith("pose.bones")}
    bones = sorted({p for p, _ in dst_fc})
    for p in bones:
        n = 4 if p.endswith("rotation_quaternion") else 3
        v0 = [src_fc[(p, i)].evaluate(t0) if (p, i) in src_fc else (1. if n == 4 and i == 0 else 0.) for i in range(n)]
        v1 = [dst_fc[(p, i)].evaluate(t2) if (p, i) in dst_fc else (1. if n == 4 and i == 0 else 0.) for i in range(n)]
        samples = {i: [] for i in range(n)}
        for f in range(t0, t2 + 1, 2):
            u = ss(t0, t2, f)
            if n == 4:
                q0, q1 = Quaternion(v0), Quaternion(v1)
                if q0.dot(q1) < 0:
                    q1.negate()
                val = list(q0.slerp(q1, u))
            else:
                val = [x0 + (x1 - x0) * u for x0, x1 in zip(v0, v1)]
            for i in range(n):
                samples[i].append((f, val[i]))
        for i in range(n):
            splice(src_rig, p, i, t0, samples[i])
    if log is not None:
        log.append(f"TRANSISI {src_rig.name} -> {dst_rig.name}: frame {t0}-{t2} (ganti rig di {t2})")


def drum_copot(S, log):
    """S09: drum lepas dari stum di puncak lemparan -> 'pop' (squash), memutar menghadap kamera, terlempar menjauh;
    badan stum terhentak ke atas dan berguling."""
    v2 = next((o for o in S.objects if o.name == "BANSTUM_Root"), None)
    v1 = next((o for o in S.objects if o.name.startswith("BANSTUM_Root.")), None)
    if not v1 or not v2:
        return
    hk = next((fc for fc in fcs(v1) if fc.data_path == "hide_render"), None)
    t = next(int(round(k.co.x)) for k in hk.keyframe_points if k.co.y < .5 and k.co.x > S.frame_start)
    b = S.frame_end
    # drum: dorongan menjauh dari badan (+ ke kiri-bawah layar) di atas jalur blocking
    for i, dv in ((0, -.55), (2, -.35)):
        fc = next(fc for fc in fcs(v1) if fc.data_path == "location" and fc.array_index == i)
        base = [(f, fc.evaluate(f)) for f in range(t, b + 1, 3)]
        write(v1, "location", i, [(f, v + dv * (1 - (1 - ss(t, t + 40, f)) ** 2) * (1 if f > t else 0)) for f, v in base])
    # yaw: mulai sejajar drum di stum, berputar 1x lebih lalu wajah menghadap kamera
    write(v1, "rotation_euler", 2, [(t, math.radians(90)), (t + 10, math.radians(-200)), (t + 24, math.radians(-375)),
                                    (t + 34, math.radians(-345))])
    # kamera worm's-eye di bawah: wajah drum (-Y) ditundukkan ke arah kamera
    write(v1, "rotation_euler", 0, [(t, 0.), (t + 24, math.radians(66)), (t + 34, math.radians(58))])
    write(v1, '["squash"]', 0, [(t, -.5), (t + 5, .35), (t + 12, -.15), (t + 20, .05), (t + 26, 0)])
    write(v1, '["cry"]', 0, [(t, 0), (t + 30, 0), (t + 50, .5)]) if "cry" in v1.keys() else None
    # badan stum: hentakan ke atas + berguling menjauh
    fz = next(fc for fc in fcs(v2) if fc.data_path == "location" and fc.array_index == 2)
    base = [(f, fz.evaluate(f)) for f in range(t - 2, b + 1, 3)]
    write(v2, "location", 2, [(f, v + .5 * ss(t, t + 14, f) * (1 if f > t else 0)) for f, v in base])
    write(v2, "rotation_euler", 0, [(t - 1, 0.), (t + 6, math.radians(25)), (b, math.radians(140))])
    write(v2, "rotation_euler", 1, [(t - 1, 0.), (b, math.radians(-60))])
    log.append(f"DRUM COPOT di frame {t}: pop + putar menghadap kamera, badan stum terhentak & berguling")
    return t


TRANS = {"S02": [("MIE_Rig", "MIE_Rig.001")], "S14": [("MIE_Rig", "MIE_Rig.001")]}       # (rig lama, rig baru) yang di blocking berganti keras


def seruput(S, log, w_up="sambil", w_end="samping"):
    """S16 'eueut oli': kaleng ditempel ke hand.R (Child Of), lengan kanan diangkat sampai ujung sedotan di bibir.
    Pose target dicari numerik (coordinate descent) supaya ujung sedotan tepat di depan bibir."""
    rig = S.objects.get("MIE_Rig")
    kal = [o for o in S.objects if o.name.startswith("KalengOli")]
    lip = S.objects.get("MIE_Bibir")
    if not rig or not kal or not lip:
        return
    a, b = S.frame_start, S.frame_end
    f_up, f_end = word_frame(w_up, a, b), word_frame(w_end, a, b)
    f_sip = word_frame("eut", a, b)
    S.frame_set(a)
    bones = ("upperarm.R", "forearm.R", "hand.R")
    PB = rig.pose.bones
    q0 = {bn: PB[bn].rotation_quaternion.copy() for bn in bones}
    hand_w = rig.matrix_world @ PB["hand.R"].matrix
    for o in kal:                                     # kaleng ikut tangan; inverse = tangan di pose dasar
        c = o.constraints.new("CHILD_OF")
        c.target, c.subtarget = rig, "hand.R"
        c.inverse_matrix = hand_w.inverted()
    # ujung sedotan (titik terjauh segmen terakhir dari pangkal), dalam ruang tangan
    s0 = next(o for o in kal if o.name.endswith("Sedotan_0"))
    sN = max((o for o in kal if "Sedotan_" in o.name), key=lambda o: int(o.name.rsplit("_", 1)[1]))
    base = sum((s0.matrix_world @ V(c) for c in s0.bound_box), V()) / 8
    tip = max((sN.matrix_world @ V(c) for c in sN.bound_box), key=lambda p: (p - base).length)
    tip_h = hand_w.inverted() @ tip
    S.frame_set(f_sip)
    bb = [lip.matrix_world @ V(c) for c in lip.bound_box]
    ctr = sum(bb, V()) / 8
    face_dir = (rig.matrix_world.to_3x3() @ V((0, -1, 0))).normalized()
    target = ctr + face_dir * (max((p - ctr).dot(face_dir) for p in bb) - .004)   # permukaan depan bibir
    ad = rig.animation_data
    act, ad.action = ad.action, None                  # tanpa aksi supaya pose bisa diuji langsung
    for bn in bones:
        PB[bn].rotation_quaternion = q0[bn]
    vl = bpy.context.view_layer
    axes = [(bn, ax) for bn in bones for ax in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    p = [0.] * len(axes)

    def apply(p):
        for bn in bones:
            q = q0[bn].copy()
            for (b_, ax), v in zip(axes, p):
                if b_ == bn and v:
                    q = q @ Quaternion(V(ax), v)
            PB[bn].rotation_quaternion = q
        vl.update()
        return rig.matrix_world @ PB["hand.R"].matrix

    def cost(p):
        hw = apply(p)
        t = hw @ tip_h
        reg = sum(v * v * (.3 if b_ == "hand.R" else .1) for (b_, _), v in zip(axes, p))
        return (t - target).length_squared + .0004 * reg
    best, step = cost(p), .5
    while step > .002:
        imp = False
        for i in range(len(p)):
            for d in (step, -step):
                q = p[:]
                q[i] += d
                c = cost(q)
                if c < best:
                    best, p, imp = c, q, True
        if not imp:
            step *= .5
    qT = {}
    apply(p)
    for bn in bones:
        qT[bn] = PB[bn].rotation_quaternion.copy()
    err = ((rig.matrix_world @ PB["hand.R"].matrix) @ tip_h - target).length
    ad.action = act
    up0, up1 = f_up, f_sip - 4
    dn0, dn1 = f_end + 2, f_end + 26
    for bn in bones:
        qa, qb = q0[bn], qT[bn]
        if qa.dot(qb) < 0:
            qb = -qb
        keys = [(a, qa), (up0, qa), (up1, qb), (dn0, qb), (dn1, qa), (b, qa)]
        keys = [(f, q) for f, q in keys if a <= f <= b]
        for c in range(4):
            write(rig, f'pose.bones["{bn}"].rotation_quaternion', c, [(f, q[c]) for f, q in keys])
    log.append(f"SERUPUT lengan naik {up0}-{up1}, sedotan di bibir s.d. {dn0}, turun {dn1} (sisa jarak {err * 100:.1f} cm)")


# ================================================================ stum / ban
def animate_ban(r, fr, log):
    v1 = "BANSTUM_DrumCap" not in " ".join(c.name for c in r.children_recursive) and not any(
        c.name.startswith("BANSTUM_Badan") for c in r.children_recursive)
    r0 = .26 if v1 else .16
    loc_ax = V((1, 0, 0)) if v1 else V((0, -1, 0))  # arah gelinding positif (lokal)
    roll, pts, prev = 0., [], None
    moving = []
    for f in fr:
        m = world(r, f)
        p = m.translation
        if prev is not None:
            d = p - prev
            if d.length < .5:
                fwd = (m.to_3x3() @ loc_ax).normalized()
                roll += d.dot(fwd) / (TAU * r0 * max(m.to_scale().x, .05)) * (1 if v1 else -1)
            moving.append(d.length * 60)
        else:
            moving.append(0.)
        prev = p
        pts.append((f, roll))
    write(r, '["roll"]', 0, pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []))
    # drum yang bergerak searah sumbunya tidak bisa menggelinding -> melompat-lompat (gaya balap karung)
    tot = side = 0.
    prev = None
    perp = []
    for f in fr:
        m = world(r, f)
        p = m.translation
        if prev is not None and (p - prev).length < .5:
            d = (p - prev).xy
            fwd = (m.to_3x3() @ loc_ax).xy.normalized()
            tot += d.length
            side += abs(d.x * fwd.y - d.y * fwd.x)
        perp.append(side)
        prev = p
    zc = next((fc for fc in fcs(r) if fc.data_path == "location" and fc.array_index == 2), None)
    grounded = (zc.evaluate(fr[0]) if zc else r.location.z) < .5    # yang melayang di udara (S09) tidak melompat
    if v1 and grounded and tot > .8 and side / tot > .6:
        hop, H = .7, .22 * r.scale.x
        zs, sq = [], []
        for i, f in enumerate(fr[::2]):
            j = i * 2
            spd = ss(.1, .6, (perp[min(j + 4, len(perp) - 1)] - perp[max(j - 4, 0)]) / (8 / 60))
            u = abs(math.sin(math.pi * perp[j] / hop))
            z0 = zc.evaluate(f) if zc else r.location.z
            zs.append((f, z0 + H * u * spd))
            sq.append((f, -.45 * (1 - u) ** 6 * spd + .15 * u * spd))
        write(r, "location", 2, zs)
        if "squash" in r.keys() and not prop_keyed(r, "squash"):
            write(r, '["squash"]', 0, sq)
        log.append(f"BAN {r.name} melompat {side / hop:.0f}x (gerak searah sumbu)")
    if "asap" in r.keys() and not prop_keyed(r, "asap"):
        write(r, '["asap"]', 0, [(f, .25 + .75 * ss(.3, 1.5, v)) for f, v in list(zip(fr, moving))[::10]])
    log.append(f"BAN {r.name} {'drum' if v1 else 'stum'} roll {roll:+.1f} putaran")


# ================================================================ kamera
def handheld(cam, rnd):
    ad = cam.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new("CAM_ANIM")
        ad.action_slot = ad.action.slots.new("OBJECT", cam.name)
        cam.keyframe_insert("rotation_euler", frame=bpy.context.scene.frame_start)
    cb = action_ensure_channelbag_for_slot(ad.action, ad.action_slot)
    for i, (st, sc_) in enumerate(((.0035, 75), (.0, 1), (.0025, 95))):
        if not st:
            continue
        fc = cb.fcurves.find("rotation_euler", index=i) or cb.fcurves.new("rotation_euler", index=i)
        if not fc.keyframe_points:
            fc.keyframe_points.insert(bpy.context.scene.frame_start, cam.rotation_euler[i])
        n = fc.modifiers.new("NOISE")
        n.strength, n.scale, n.phase, n.depth = st * 2, sc_, rnd.random() * 100, 1


def run(sid):
    src = SRC / f"{sid}_blocking.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    S = bpy.context.scene
    fr = list(range(S.frame_start, S.frame_end + 1))
    rnd = random.Random(sid)
    log = []
    for o in [o for o in S.objects if o.type == "ARMATURE"]:
        animate_rig(o, fr, rnd, log)
    for src, dst in TRANS.get(sid, []):
        trans_pose(S, S.objects[src], S.objects[dst], log=log)
    if sid == "S09":
        drum_copot(S, log)
    if sid == "S16":
        seruput(S, log)
    for o in [o for o in S.objects if o.name.split(".")[0] == "BANSTUM_Root"]:
        animate_ban(o, fr, log)
    log += face(sid, list(S.objects), fr)
    nb = ns = 0
    for o in [o for o in S.objects if o.name.split(".")[0].endswith("_Root")]:
        rr = random.Random(sid + o.name.split(".")[0])   # salinan tokoh yang sama (ganti rig) kedip & goyang serempak
        for k in [k for k in o.keys() if k.endswith("blink")]:
            nb += blinks(o, k, fr, rr)
        for k, per in (("hair_sway", 3.1), ("skirt_sway", 2.4), ("noodle_sway", 2.2), ("jubah_kibar", 1.4),
                       ("angin", 3.5), ("sway", 4.0)):
            ns += sway(o, k, fr, rr, per)
        if "steam_phase" in o.keys() and o.get("steam", 0) > 0 and not prop_keyed(o, "steam_phase"):
            fc = write(o, '["steam_phase"]', 0, [(fr[0], 0.), (fr[0] + 120, 1.)])
            fc.keyframe_points[0].interpolation = "LINEAR"
            fc.modifiers.new("CYCLES")
    if S.camera:
        handheld(S.camera, rnd)
    S["anim"] = "build_anim.py: siklus gerak prosedural di atas blocking"
    # setelan render final (sama dengan paket Vast.ai lain): 1080x1920 penuh, 32 sample, motion blur seperti tidur-duluan
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, 100
    S.render.fps = 60
    S.eevee.taa_render_samples = 32
    S.render.use_motion_blur = True
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{sid}_anim.blend"), compress=True)
    for line in log:
        print(f"{sid} {line}", flush=True)
    print(f"ANIM {sid} kedip {nb}, sway {ns}", flush=True)


for sid in SEL:
    run(sid)
