"""blender -b --factory-startup --python-exit-code 1 -P scripts/aset.py -- chr | prop | veh | set:<nama>  -> Assets/murid-les-palsu/assets/*.blend"""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from aset_alat import *  # noqa: E402,F401,F403
import aset_tokoh_prop as TPR  # noqa: E402


def deret(pre, tb):
    K.bersih()
    for i, (n, fn) in enumerate(tb.items()):
        c = C.new_col(pre + n); P.pasang(fn, pre + n, c, ((i % 6) * 6, (i // 6) * 6, 0)); c["keterangan"] = (fn.__doc__ or "").strip()
        if hasattr(fn, "arah"): c["arah_qa"] = fn.arah
    C.save_blend(OUT / f"{pre}muridlespalsu.blend"); print("@@", pre, len(tb), len(bpy.data.objects), flush=True)


for a in sys.argv[sys.argv.index("--") + 1:]:
    t = time.time()
    if a == "chr": K.bersih(); TPR.tokoh_semua(); C.save_blend(OUT / "CHR_muridlespalsu.blend")
    elif a == "prop": deret("PROP_", TPR.PROP)
    else:
        import aset_set as ST
        if a == "veh": deret("VEH_", ST.VEH)
        else: K.bersih(); ST.SET[a[4:]]()
    print(f"@@ {a} {time.time() - t:.0f} dtk", flush=True)
