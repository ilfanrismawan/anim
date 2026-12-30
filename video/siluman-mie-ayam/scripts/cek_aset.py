"""Cek angka: loop 1 = 61, kaki diam, driver sah, gambar terbungkus. sh scripts/run.sh cek_aset deyan|hantu|props|teman1..3"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
g = sys.argv[sys.argv.index("--") + 1]; p, rg, ak = dict(deyan=(DEYAN, "DEYAN_Rig", ["DEYAN_POSE_Geser", "DEYAN_POSE_Jempol"]), hantu=(HANTU, "MIE_Rig", ["MIE_POSE_Geser", "MIE_POSE_Nagih"]), props=(PROPS, None, []), **{f"teman{i}": (TEMAN, f"TMN{i}_Rig", [f"TMN{i}_POSE_{n}" for n in ("Netral", "Panik", "Mangkok", "Telunjuk", "Tabur")]) for i in (1, 2, 3)})[g]
bpy.ops.wm.open_mainfile(filepath=str(p)); s = bpy.context.scene; D = bpy.data; buruk = []
for a in ak:
    r = D.objects[rg]; r.animation_data.action = D.actions[a]; r.animation_data.action_slot = D.actions[a].slots[0]; X = {}
    for f in range(1, 62, 3):
        s.frame_set(f); X[f] = {b.name: b.matrix.copy() for b in r.pose.bones}
    loop = max((X[1][n].translation - X[61][n].translation).length for n in X[1]); kaki = [max((X[f][n].translation - X[1][n].translation).length for f in X) for n in X[1] if n.startswith("foot")]
    gerak = max((X[f]["pelvis"].translation - X[1]["pelvis"].translation).length for f in X); print(f"QA {a} loop {loop*1000:.2f} mm, kaki geser {max(kaki, default=0)*1000:.2f} mm, pinggul gerak {gerak*100:.1f} cm")
s.frame_set(20)
for kol in (D.objects, D.shape_keys, D.materials, D.meshes, D.armatures):
    for o in kol:
        for idb in (o, getattr(o, "node_tree", None)):
            for d in (idb.animation_data.drivers if idb and idb.animation_data else []):
                if not d.is_valid or not d.driver.is_valid or any(t.id is None for v in d.driver.variables for t in v.targets): buruk.append((o.name, d.data_path, d.driver.expression))
print("QA driver rusak", len(buruk), buruk[:4]); print("QA gambar tak terbungkus", [i.name for i in D.images if i.source == "FILE" and not i.packed_file], "library luar", [l.filepath for l in D.libraries])
