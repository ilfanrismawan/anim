"""Tiga batu nisan asli untuk digigit trio -> assets/props/PROP_NisanTrio.blend. NISAN_<JULE|ASEP|ABEL>_Root, masing-masing punya `gigit` 0..3."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start()
C0 = r"D:\Anim\Assets\jule-nyemil-batu-nisan\assets\props\PROP_Nisan.blend"
for i, P in enumerate(("JULE", "ASEP", "ABEL")):
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(C0, link=False) as (s, d): d.collections = ["PROP_NisanCamilan"]
    c = d.collections[0]; bpy.context.scene.collection.children.link(c); c.name = f"PROP_Nisan_{P}"
    for o in c.all_objects: o.name = f"NISAN_{P}_Root" if o.name.startswith("NISAN_Root") else f"{P}_{o.name.split('.0')[0]}"
    r = bpy.data.objects[f"NISAN_{P}_Root"]; r.location.x = i * .9; r["gigit"] = (2., 3., 2.)[i]; r.update_tag()
    print("@", P, [(o.name, o.parent and o.parent.name) for o in c.all_objects][:6])
bpy.data.orphans_purge(do_recursive=True)
save("props/PROP_NisanTrio.blend")
