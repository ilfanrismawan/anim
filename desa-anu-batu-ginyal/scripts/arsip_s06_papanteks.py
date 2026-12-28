# ======================================================================= S06 hujan stempel penderitaan
STEMPEL = [(29.50, "SUSAH"), (30.56, "RIPUH"), (34.68, "PANUAN"), (35.48, "PENYAKITAN"), (37.66, "GAGAL"), (38.40, "MENINGGAL\nBESOK"), (39.46, "DIMUSUHI\nMASYARAKAT"),
           (40.74, "DIBENCI\nREZIM"), (41.74, "DIJAUHI\nBABATEMEN"), (43.04, "JOMBLO\nSEUMUR HIDUP"), (45.06, "ASAM\nLAMBUNG"), (45.92, "DIOMONGIN\nTETANGGA")]


def S06():
    t0, t1 = new_scene("S06", "siang", 0)
    cast(DEYAN=((0, .4, 0), 180))
    keyrig("DEYAN", t0)
    for k, (sm, br) in enumerate(((.4, .5), (0, .9), (-.5, 1), (-.8, 1))):
        prop("DEYAN", smile=sm, brow_up=br, t=t0 + (t1 - t0) * k / 3.4)
    turn("DEYAN", "chest", x=-4, t=t1 - 1)
    light("Key", "AREA", (1.4, 2.8, 2.6), (0, .4, 1.4), 80, (1, .93, .82), 1)
    co = cam([(t0, (0, 3.6, 1.42), (0, .4, 1.60), (.5, .64), 44), (t1, (0, 3.35, 1.42), (0, .4, 1.60), (.5, .64), 44)])
    upd()
    colr = [(.62, .02, .015), (.02, .08, .42), (.36, .02, .25), (.62, .20, .01)]
    slot = [(.22, .885), (.74, .88), (.21, .81), (.76, .80), (.19, .735), (.80, .715), (.24, .41), (.75, .405), (.22, .52), (.70, .52), (.80, .615), (.5, .655)]
    M, fb = co.matrix_world.copy(), cc._frame_box(co, bpy.context.scene)
    for i, ((k, teks), (u, v)) in enumerate(zip(STEMPEL, slot)):
        d = 1.75 - i * .012
        x0, x1, y0, y1, z = fb
        pos = M @ (V((x0 + u * (x1 - x0), y0 + v * (y1 - y0), z)) * (d / -z))
        r = C.empty(f"Stempel{i}", pos, None, bpy.context.scene.collection)
        r.rotation_euler = (M.to_3x3() @ Matrix.Rotation(R((-9, 7, 6, -8, 11, -6, -7, 8, 5, -9, -4, 3)[i]), 3, "Z")).to_euler()
        n = teks.split("\n")
        w, h = .036 * max(map(len, n)) + .06, .060 * len(n) + .05
        warna = clay("TintaPutih", (.97, .95, .90), .6, 0, .0, (1, .97, .9), .35)
        col = bpy.context.scene.collection
        C.box(f"St{i}_Kertas", (0, 0, 0), (w, h, .006), clay(f"KertasTinta{i % 4}", colr[i % 4], .7, 0, .01), col, r, bevel=.004)
        for sg in (-1, 1):
            C.box(f"St{i}_H{sg}", (0, sg * (h / 2 - .011), .0045), (w - .018, .006, .003), warna, col, r, bevel=0)
            C.box(f"St{i}_V{sg}", (sg * (w / 2 - .011), 0, .0045), (.006, h - .018, .003), warna, col, r, bevel=0)
        C.text_obj(f"St{i}_Teks", teks, (0, 0, .0045), (0, 0, 0), .047, warna, col, r, .0012)
        t = k
        key(r, "scale", t - .10, (.0001,) * 3)
        key(r, "scale", t - .08, (1.4,) * 3)
        key(r, "scale", t + .05, (.68,) * 3)
        key(r, "scale", t + .14, (.74,) * 3)
    simpan("S06")

