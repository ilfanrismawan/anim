# Wireless Charging FX — v001

Aset keenam: rig visual medan, arus AC/DC, zona panas kualitatif, serta legenda. Aset TX, RX dan POWER ditautkan melalui library; geometri dan material sumber tidak diedit. Tidak membuat UI_CHARGE atau assembly video final.

## File dan pemakaian

- `wireless_charging_fx_v001.blend`: append/link collection **`WC_FX`**.
- Root/kontrol `FX_Master`. Collection anak `WC_FX_Field`, `WC_FX_AC`, `WC_FX_DC`, `WC_FX_Heat`, `WC_FX_Legend`, `WC_FX_Anchors`.
- `PREVIEW_FX_Studio` berisi kamera, lampu, lantai dan instance TX/RX/POWER. Tautan sumber disimpan relatif; folder sumber tetap dibutuhkan.
- Skrip `D:/Anim/arsip/scripts/build_wireless_fx_v001.py` memakai helper yang sudah ada tanpa menjalankan pembuat objek lama.
- Preview: `fx_field.png`, `fx_flow.png`, `fx_heat.png`, `fx_overview.png`.
- Demo motion: 60 frame sumber pada 30 fps, disampling setiap dua frame menjadi 30 gambar pada **15 fps / 360×360 / 2 detik**. Ini tes gerak aset, bukan standar ekspor film final.

## Kontrol aktual

Semua berada pada **Custom Properties `FX_Master`**, dapat diberi keyframe:

|Properti|Rentang|Fungsi|
|---|---|---|
|`powered`|0–1|Mematikan/menampilkan medan dan marker arus. Tidak menghapus bentuk referensi atau grafik statis POWER.|
|`phase`|radian visual|Mengarahkan pembalikan marker dan perubahan kuat visual. Fase diperlambat; bukan frekuensi charging nyata.|
|`receiver_visual_gain`|0–1|Kekuatan visual marker penerima/DC; bukan nilai coupling atau efisiensi terukur.|
|`heat_level`|0–1|Kuat overlay panas; bukan temperatur atau Kelvin. Dapat tetap ada setelah power off.|
|`show_field`|0–1|Layer kontur medan dan arah.|
|`show_ac`|0–1|Marker AC pada jalur rangkaian penerima menuju POWER.|
|`show_dc`|0–1|Marker DC pada keluaran POWER.|
|`show_heat`|0–1|Layer zona panas.|

Jika properti diubah lewat Python, lakukan `master.update_tag()` dan `bpy.context.view_layer.update()` agar dependency graph mengevaluasi driver. Perubahan UI/keyframe mengikuti evaluasi Blender. Driver memakai ekspresi matematika sederhana tanpa handler atau custom namespace Python.

Demo: daya off pada frame 1–4, on 5–48, off 49–60. Fase berlanjut untuk tes; ketika daya off, medan dan marker arus tidak terlihat. Overlay panas memudar pada bagian akhir, bukan hilang seketika. Kontrol ini khusus visual demonstrasi, bukan model respons termal nyata.

## Makna dan batas ilmiah

- **Cyan:** delapan kontur tertutup dan marker arah medan magnet. Garis, warna, ukuran, ketebalan dan perubahan intensitas bersifat ilustratif. Tidak berupa laser, arcing atau lintasan elektron yang melompat antara TX dan RX.
- **Tembaga:** marker arus konvensional AC pada rangkaian lokal RX ke POWER, berbalik arah dan bergerak bolak-balik; marker pada pasangan jalur pergi dan kembali berlawanan. Ini bukan kecepatan elektron atau arus terukur. Kesamaan timing marker dengan fase TX adalah pilihan pedagogis; bukan klaim sudut fase receiver/impedansi nyata. Jangan menyamakan pembalikan marker arus AC dengan aliran daya rata-rata yang selalu bolak-balik.
- **Hijau:** marker arus DC pada jalur keluaran dan return yang berlawanan arah. Jalur berakhir pada anchor konseptual menuju baterai, bukan pin baterai Apple yang telah diverifikasi.
- **Amber:** zona panas kualitatif. Bukan asap, api, simulasi panas, termografi atau nilai temperatur.

Rute AC dimulai pada anchor AC RX dan berakhir di anchor AC POWER. Tidak ada jalur arus yang melintasi celah TX/RX. Kontur medan boleh melewati geometri material; itu bukan tumbukan partikel. `connections.json` mencatat pemetaan anchor.

Prinsip induksi dan pemanasan bersandar pada register riset proyek yang sebelumnya diperiksa: [Wireless Power Consortium](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/) dan [Apple wireless charging](https://support.apple.com/en-us/108377). Percobaan membuka ulang pada tahap ini mengalami timeout/HTTP 429; tidak mengklaim pemeriksaan halaman baru berhasil. Tidak menambahkan angka frekuensi, watt, temperatur, efisiensi, peta kutub atau karakteristik proprietary.

## Tata letak dan integrasi nanti

Layout saat ini adalah presentasi edukasi: TX pusat X=-55 mm, Z=-16 mm; RX X=-55 mm, Z=18 mm dengan rotasi X=180°; POWER X=65 mm dan skala instance 0,65. Jarak diperbesar, bukan jarak transfer nyata. Studio tidak menunjukkan fit komponen di dalam housing tertutup.

`WC_FX` berisi geometri rig dan lima anchor layout. Transform root memindahkan seluruh FX; retarget ke shot baru memerlukan penyesuaian anchor/rute dan referensi coil secara konsisten. File ini belum merupakan rig universal yang otomatis membengkokkan medan untuk semua jarak/offset. `receiver_visual_gain` tidak menghitung misalignment dari posisi objek.

Tes frame maju/mundur, pemadaman, gain nol, pemisahan layer, driver, library, PNG, serta hash sumber dicatat dalam `validation.json`. Preview film final tetap mengikuti VO sekitar 67,3 detik dan belum dirender di sini.

STOP setelah FX dan tes geraknya. UI_CHARGE belum dimulai.
