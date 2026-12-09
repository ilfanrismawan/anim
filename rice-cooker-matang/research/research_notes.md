# Catatan riset — Bagaimana rice cooker tahu nasinya sudah matang?

Status: **Phase 0 (Discover / Verify) selesai — menunggu persetujuan sebelum Phase 1 (Story).**

## Audit workspace
- Tidak ada proyek/aset rice cooker di `D:\Anim`. Aset `Assets/WirelessChargingMagnet` dan `WirelessChargingPower` mungkin bisa jadi referensi material magnet/kabel, tapi tidak dipakai langsung (beda objek).
- Aset dapur dari `Assets/loft_13_living_room_interior` / `low_poly_living_room` bisa dipertimbangkan untuk set pembuka (perlu dicek di Phase 2).

## Inti mekanisme (yang boleh dinarasikan)
1. Air mendidih menahan suhu dasar panci di sekitar titik didih (C1 — verified).
2. Saat air habis diserap beras/menguap, suhu dasar panci naik (C2 — verified).
3. Di bawah panci ada sensor yang menempel; di dalamnya ada magnet dan logam khusus yang "berhenti tertarik magnet" saat terlalu panas (C3 — qualified).
4. Magnet lepas → pegas menarik turun → pemanas masak putus → mode hangat (C4 — qualified).
5. Menekan tombol menempelkan magnet lagi (C5 — qualified).

Kalimat kunci untuk anak 7 tahun: **"Rice cooker tidak melihat nasi. Ia menunggu airnya habis."**

## Batasan / yang ditahan
- Tidak menyebut angka suhu sensor (paten: ">100 °C" dan contoh "130 °C"; model nyata bervariasi).
- Tidak menyebut "titik Curie" di VO (istilah tidak ada di sumber yang dibaca; secara fisika setara "titik transisi magnetik", tapi terlalu teknis).
- Tidak menyebut termostat bimetal (C7), sebab bunyi "klik" (C8), atau rice cooker digital (C9) sebagai fakta.
- Desain rice cooker generik, tanpa merek/logo.
- Sumber utama adalah paten desain lama (Toshiba, 1978–1979) + Wikipedia. Mekanisme magnet dan pegas konsisten di kedua paten. Untuk keyakinan lebih tinggi, opsional: bongkar/foto rice cooker mekanis nyata sebagai referensi bentuk sensor.

## Metafora visual yang aman
- Air = "rem suhu": selama ada air, panas tidak bisa naik.
- Magnet "menggenggam" cakram logam; saat panas, genggaman melemah dan lepas (metafora, bukan klaim tangan sungguhan).

## Ide virtual cinematography (dipilih per shot di Phase 1/7, bukan kuota)
- Multi-scale: dari dapur → menembus dinding rice cooker (cutaway) → ke sensor.
- Fly-through gelembung air yang makin sedikit.
- X-ray reveal sensor + pegas di bawah panci.
- Time-frozen saat magnet tepat lepas.

## Sumber
Lihat `sources.json` (S1–S3, semuanya dibuka dan dibaca 2026-11-20).
