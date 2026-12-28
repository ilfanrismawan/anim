"""Samakan tanda quaternion antar key (q dan -q arahnya sama, tapi interpolasinya berputar penuh).
Dipakai build_mukbang.py; bisa juga: blender -b scenes/mukbang.blend -P lurus_quat.py  -> perbaiki + tulis daftar frame terdampak."""
import bpy, math, json, os


def luruskan():
    kena = {}
    for a in bpy.data.actions:
        for lay in a.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    grup = {}
                    for fc in cb.fcurves:
                        if fc.data_path.endswith("rotation_quaternion"):
                            grup.setdefault(fc.data_path, {})[fc.array_index] = fc
                    for jalur, g in grup.items():
                        if len(g) != 4:
                            continue
                        ks = [g[i].keyframe_points for i in range(4)]
                        n = len(ks[0])
                        assert all(len(k) == n and all(abs(k[j].co.x - ks[0][j].co.x) < 1e-3 for j in range(n)) for k in ks), (a.name, jalur)
                        for j in range(1, n):
                            if sum(k[j].co.y * k[j - 1].co.y for k in ks) < 0:
                                if ks[0][j - 1].interpolation != "CONSTANT":
                                    kena.setdefault(a.name, []).append((ks[0][j - 1].co.x, ks[0][j].co.x))
                                for m in range(j, n):
                                    for k in ks:
                                        p = k[m]
                                        p.co.y, p.handle_left.y, p.handle_right.y = -p.co.y, -p.handle_left.y, -p.handle_right.y
                        for i in range(4):
                            g[i].update()
    return kena


if __name__ == "__main__":
    k = luruskan()
    fr = sorted({f for v in k.values() for a, b in v for f in range(math.floor(a), math.ceil(b) + 1) if 1 <= f <= 900})
    for n, v in k.items():
        print("KENA", n, len(v), v[:8])
    print("FRAME", len(fr), fr)
    print("SISA", len(luruskan()))
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qa", "ulang.json")
    json.dump(fr, open(q, "w"))
    bpy.ops.wm.save_mainfile()
