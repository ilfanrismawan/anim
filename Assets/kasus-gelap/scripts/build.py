"""blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- <slug> [chr] [prop] [veh] [set | set:<nama>]
Keluaran: <slug>/CHR_*.blend, PROP_*.blend, VEH_*.blend, SET_*.blend. Tanpa bagian = semua."""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kg as K, kasus_a, kasus_b, kasus_c  # noqa: E401
import bpy
KASUS = {**kasus_a.KASUS, **kasus_b.KASUS, **kasus_c.KASUS}


def deret(pre, tb, slug):
    K.bersih()
    for i, (n, fn) in enumerate(tb.items()):
        c = K.C.new_col(pre + n); K.P.pasang(fn, pre + n, c, ((i % 6) * 6, (i // 6) * 6, 0))
        if hasattr(fn, "arah"): c["arah_qa"] = fn.arah
        c["keterangan"] = (fn.__doc__ or "").strip()
    K.C.save_blend(K.C.ASSETS_DIR / f"{pre}{slug.replace('-', '_')}.blend"); print("@@", pre, slug, list(tb), len(bpy.data.objects), flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; slug, mau = a[0], a[1:] or ["chr", "prop", "veh", "set"]; k = KASUS[slug]
    K.C.ASSETS_DIR = K.C.ROOT / slug; K.C.ASSETS_DIR.mkdir(exist_ok=True); K.BC.POSES.update(kasus_a.POSE)
    for m in mau:
        t = time.time()
        if m == "chr": K.bersih(); k["chr"](); K.C.save_blend(K.C.ASSETS_DIR / f"CHR_{slug.replace('-', '_')}.blend"); print("@@ CHR", slug, [c.name for c in bpy.context.scene.collection.children], flush=True)
        elif m == "prop": deret("PROP_", k["prop"], slug)
        elif m == "veh" and k.get("veh"): deret("VEH_", k["veh"], slug)
        elif m.startswith("set"):
            for n, fn in k["set"].items():
                if m == "set" or m == f"set:{n}": K.bersih(); fn()
        print(f"@@ {slug} {m} {time.time() - t:.0f} dtk", flush=True)
