"""blender -b --factory-startup -P scripts/audit.py -- : buka tiap .blend, tulis katalog.json, laporkan masalah."""
import bpy, json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]; out, bad = {}, []
PEL = ("DUKUN", "REKAN", "MURIDPALSU", "TUANRUMAH", "BAYANGAN", "PELAKU", "TERDAKWA", "PENIPU", "TUKANG", "DOKTER", "PERAWAT", "PESERTA1", "SILUET")
MUKA = re.compile(r"_(Eye|Pupil|Mouth|Smile|Brow|Lip|Iris|Lid|Moustache|Teeth|Mata|Alis|Mulut)", re.I)
for f in sorted(R.glob("*/*.blend")):
    if f.parent.name in ("qa", "scripts", "tex"): continue
    try: bpy.ops.wm.open_mainfile(filepath=str(f))
    except Exception as e: bad.append(f"{f.name}: tidak terbuka {e}"); continue
    n = f"{f.parent.name}/{f.name}"
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file: bad.append(f"{n}: gambar tidak terkemas {i.name}")
    if bpy.data.libraries: bad.append(f"{n}: masih menaut file lain")
    ks = [c for c in bpy.data.collections if c.name.startswith(("CHR_", "PROP_", "VEH_", "SET_"))]
    if not ks: bad.append(f"{n}: tanpa koleksi aset")
    for c in ks:
        if not any(o.type == "MESH" for o in c.all_objects): bad.append(f"{n}: {c.name} kosong")
        if c.name.startswith("CHR_") and any(k in c.name.upper().split("_", 2)[2] for k in PEL):
            m = [o.name for o in c.all_objects if MUKA.search(o.name) and o.type == "MESH" and not o.hide_render]
            if m: bad.append(f"{n}: {c.name} punya fitur wajah {m[:4]}")
    if f.name.startswith("SET_") and not bpy.data.lights: bad.append(f"{n}: tanpa lampu")
    names = sorted(o.name for o in bpy.data.objects)
    out[n] = dict(koleksi={c.name: c.get("keterangan", "") for c in ks}, anchor=[x for x in names if x.startswith("ANCHOR_")], gerak=[x for x in names if x.endswith("_Pivot")], kamera=[x for x in names if x.startswith("CAM_")], preset=sorted({str(o["preset"]) for o in bpy.data.objects if "preset" in o}), gambar=sorted(m.name for m in bpy.data.materials if m.name.startswith("IMG_")))
(R / "katalog.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
print("AUDIT file", len(out)); [print("MASALAH", b) for b in bad]
