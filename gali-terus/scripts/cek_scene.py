"""Buka tiap scenes/shot_Sxx.blend: format benar, gambar tertanam, dan semua kontrol tertutup sampai katanya."""
import json, os, sys, bpy
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/"scripts")); import waktu_vo as W
P = {d["id"]: d for d in json.loads((R/"shot_plan.json").read_text(encoding="utf-8"))["shots"]}
for sid in sys.argv[sys.argv.index("--")+1:]:
    d = P[sid]; bpy.ops.wm.open_mainfile(filepath=str(Path(os.environ.get("SCENES", R/"scenes"))/f"shot_{sid}.blend")); S = bpy.context.scene; e = []; fr = lambda t: round((t-d["awal_shot"])*60)+1
    if (S.render.fps, S.render.resolution_x, S.render.resolution_y, S.frame_start, S.frame_end) != (60, 1080, 1920, 1, d["frames"]): e.append("format")
    if not S.camera or S.render.engine != "BLENDER_EEVEE": e.append("kamera/engine")
    e += [f"gambar lepas {i.name}" for i in bpy.data.images if i.source == "FILE" and i.users and not i.packed_file]
    if bpy.data.libraries: e.append("masih link")
    n = 0
    for r, k, a, b, t, du in W.KUNCI[d["adegan"]]:
        o = bpy.data.objects.get(r)
        if not o: continue
        n += 1
        if k == "pompa" and sid in ("S25", "S26"): continue   # pompa memang bergerak di sini
        if not d["kunci"] and any(not c.hide_render for c in o.children_recursive if c.type == "MESH"): e.append(f"{r} terlihat tanpa tanda kunci")
        for f, v in ((1, None), (min(d["frames"], fr(t)), a), (d["frames"], None), (fr(t+du)+1, b)):
            if not 1 <= f <= d["frames"]: continue
            S.frame_set(f); x = o[k]; v = b if sid == "S28" else a if f <= fr(t) else b if f >= fr(t+du) else None
            if v is not None and abs(x-v) > 1e-4: e.append(f"{k} f{f}={x:.2f}, harusnya {v}")
    nk = 0
    for A in bpy.data.actions:
        for c in [c for l in A.layers for st in l.strips for b in st.channelbags for c in b.fcurves]:
            kp = [q.co for q in c.keyframe_points]; nk += len(kp); batas = {"rotation_euler": .75, "location": .35}.get(c.data_path)
            if batas and not any(x in A.name for x in ("SHT_Tanah",)):
                j = max((abs(y[1]-x[1])/max(1, y[0]-x[0]) for x, y in zip(kp, kp[1:])), default=0)
                if j > batas: e.append(f"loncat {A.name} {c.data_path}[{c.array_index}] {j:.2f}/frame")
    if nk < 50: e.append("belum beranimasi")
    print("CEK", sid, e or "OK", f"kontrol={n}", flush=True)
