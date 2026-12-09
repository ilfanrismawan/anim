"""Copy shot scenes into a bundle staging folder, packing external images/fonts so the .blend is
self-contained on Linux (relative Windows paths like //..\\assets\\x.png break there).
Sources are never modified: each file is opened and saved with copy=True to the destination.

  blender -b --python pack_scenes.py -- <src1.blend> <dst1.blend> [<src2> <dst2> ...]
Prints PACKED / MISSING lines; exits 1 if any external file is missing.
"""
import sys, pathlib
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
bad = 0
for src, dst in zip(args[0::2], args[1::2]):
    bpy.ops.wm.open_mainfile(filepath=src)
    ext = [i for i in bpy.data.images if i.source in ("FILE", "SEQUENCE", "MOVIE") and i.filepath and not i.packed_file]
    ext += [f for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
    miss = [d.filepath for d in ext if not pathlib.Path(bpy.path.abspath(d.filepath)).exists()]
    if bpy.data.libraries:
        miss += [f"LIBRARY {l.filepath}" for l in bpy.data.libraries]     # linked libraries are not packed here
    if miss:
        print("MISSING", src, miss); bad += 1
        continue
    if ext:
        bpy.ops.file.pack_all()
    pathlib.Path(dst).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
    print("PACKED" if ext else "COPIED", pathlib.Path(src).name, len(ext), "external file(s)")
sys.exit(1 if bad else 0)
