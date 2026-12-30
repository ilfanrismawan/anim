"""blender -b --factory-startup --python-exit-code 1 -P scripts/cek_aset.py : buka semua blend dan periksa aturan aset."""
import bpy, pathlib, re
A = pathlib.Path(__file__).resolve().parents[3] / "Assets"; M = A / "murid-les-palsu/assets"; bad = []; tot = 0
MUKA = re.compile(r"_(Eye|Pupil|Mouth|Brow|Teeth|Tongue|Blush|Kelopak)", re.I)
WAJIB = {"PROP": ["Koper_Gagang_Pivot", "Koper_Genangan_Pivot", "Koper_Gantungan_Pivot", "SiluetIbu_Pivot", "SiluetAnak_Pivot", "BayanganIbu_Pivot", "Map0_Sampul_Pivot", "Catatan_Tinta_Pivot", "Label_Pivot", "Seragam_Gantungan_Pivot", "Kulkas_Pintu_Pivot", "Pupil_Pivot", "Kalender_24_Pivot", "TanganYouKa_Pivot"], "CHR": ["SOPIR_Topi_Pivot", "PELAKUSERAGAM_Gantungan_Pivot", "IBU_Head", "PELAKU_Head"], "VEH": ["Taksi_Bagasi_Pivot", "Taksi_PintuSopir_Pivot", "ANCHOR_Taksi_Koper"], "SET_dalam_taksi": ["Setir_Pivot", "Spion_Pivot", "KalenderDasbor_Pivot", "CAM_SPION"], "SET_kamar_les": ["PintuKamar_Pivot", "Kalender_24_Pivot", "ANCHOR_HP"], "SET_ruang_makan": ["ANCHOR_Ibu", "Kulkas_Pintu_Pivot"], "SET_jalan_malam": ["ANCHOR_Taksi"], "SET_jembatan_malam": ["ANCHOR_Taksi"]}
for f in sorted(M.glob("*.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(f)); n = f.stem; tot += 1; D = bpy.data
    bad += [f"{n}: gambar tidak terkemas {i.name}" for i in D.images if i.source == "FILE" and not i.packed_file]; bad += [f"{n}: menaut {l.filepath}" for l in D.libraries]
    bad += [f"{n}: tidak ada {o}" for k, v in WAJIB.items() if n.startswith(k) for o in v if o not in D.objects]
    bad += [f"{n}: pelaku punya muka {o.name}" for o in D.objects if o.name.startswith("PELAKU") and o.type == "MESH" and MUKA.search(o.name)]
    bad += [f"{n}: pink di {o.name}" for o in D.objects if o.type == "MESH" and any(m and m.name.startswith("PINK") for m in o.data.materials) and "Gantungan" not in o.name]
    for m in D.materials:   # warna jenuh ke arah pink di luar gantungan
        b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if b and not m.name.startswith(("PINK", "Clay_Blush", "Clay_Tongue", "Clay_Lip")): r, g, bl = b.inputs["Base Color"].default_value[:3]; (r > .5 and bl > g * 1.25 and r > bl * 1.1) and bad.append(f"{n}: warna mirip pink {m.name}")
    if n.startswith("PROP"): q = [o for o in D.objects if o.name.startswith("LayarHP")]; (len(q) == 54 and sorted(o["urutan"] for o in q) == list(range(54))) or bad.append(f"layar dinding {len(q)}")
    print("@@", n, len(D.objects), "objek", round(f.stat().st_size / 1e6, 2), "MB")
for f, k in (("disket-btk/assets/CHR_disketbtk.blend", ["Polisi1", "Polisi2"]), ("disket-btk/assets/SET_kantor_polisi.blend", ["SET_"]), ("tukang-ledeng/assets/SET_sel.blend", ["SET_"]), ("kasus-gelap/jung-yoo-jung/SET_tepi_sungai.blend", ["SET_"]), ("kasus-gelap/jung-yoo-jung/SET_koridor_apartemen.blend", ["SET_"]), ("kasus-gelap/jung-yoo-jung/PROP_jung_yoo_jung.blend", ["PROP_buku_les"])):
    with bpy.data.libraries.load(str(A / f)) as (a, _): c = list(a.collections)
    bad += [f"{f}: tidak ada {x}" for x in k if not any(x.lower() in y.lower() for y in c)]
print("@@ berkas", tot, "| MASALAH:", bad or "tidak ada")
