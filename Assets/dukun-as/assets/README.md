# Aset 3D Dukun AS
Blender 5.2, Eevee, 1080x1920, 60 fps. Tekstur di `tex/ui/` (path relatif). Bangun ulang: `python scripts/make_ui.py`, lalu `bash qa/bangun.sh tokoh prop jalan_desa ladang_tebu rumah_dukun kantor_polisi pengadilan`.

| File | Isi |
|---|---|
| `CHR_dukunas.blend` | maneh (penarik becak, fx `handuk`/`caping`), Penumpang, Dukun, Polisi1-2, Warga1-3, Hakim |
| `VEH_becak.blend` | Becak bergandengan samping: roda, stang, pedal, atap punya `*_Pivot`; `ANCHOR_Pengayuh`, `ANCHOR_Penumpang` |
| `PROP_dukunas.blend` | 20 properti, muka ke -Y |
| `SET_jalan_desa.blend` | Jalan, kebun tebu, rumah dukun dari luar; lampu `sore`, `malam`, `pagi` |
| `SET_ladang_tebu.blend` | `GRP_LadangUtuh`, `GRP_LadangGalian`, `GRP_42Lilin` (nyalakan satu saja); lampu `pagi`, `sore`, `malam`, `lilin` |
| `SET_rumah_dukun.blend` | Ruang tamu; pintu lemari dan tutup peti bisa dibuka; lampu `geledah` |
| `SET_kantor_polisi.blend` | Kantor 1997, papan benang merah; lampu `siang`, `malam` |
| `SET_pengadilan.blend` | Ruang sidang |

## Aturan pakai
- Pose: `BC.apply_pose` lewat `scripts/build_characters.py`. Tambahan: `kayuh`, `sila`, `borgol`, `lapor`, `bisik`. Contoh: `scripts/qa_gabung.py`.
- Penumpang sengaja tanpa wajah: rekam dari belakang atau samping. Dukun hanya siluet, bukan tiruan orang aslinya.
- Selendang penumpang (`tex/ui/selendang.png`) sama dengan yang ada di `PROP_kotak_bukti`.
- 42 korban diwakili 42 lilin. Tidak ada jenazah dan tidak ada benda ritual.
- Benang di papan: skala Z `Benang0..11_Pivot` dari 0 ke 1. Layar HP: ganti gambar node `IMAGE` ke `hp_chat_2.png`.
- Tutup peti di dalam lemari maksimal -88 derajat.
