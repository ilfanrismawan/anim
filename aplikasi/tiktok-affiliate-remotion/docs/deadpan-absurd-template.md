# Template Naskah "Deadpan Absurd Storyteller" (Pola Referensi Bakso)

Dokumen ini membedah naskah referensi **"Bangun Tidur Jadi Bakso"** menjadi **template siap isi** agar kamu bisa menulis naskah orisinal sendiri untuk produk TikTok Affiliate apa pun.

---

## 1. Kenapa Naskah Ini Bekerja di TikTok?
Berbeda dari 5 audio *"Jangan pernah..."* (yang memakai alur sebab-akibat birokrasi), naskah referensi ini memakai **rantai asosiasi absurd (*non-sequitur chain*)**:
- Setiap 1–2 kalimat langsung melompat ke objek lokal yang familiar (**Bakso, Pak RT, Kipas Angin, Sayur Asem, Ibu-ibu Komplek, Mi Instan, Kulkas**).
- Disampaikan dengan suara **tenang, datar, dan serius (*deadpan*)**, sehingga otak penonton terus menunggu *"habis ini ngaco ke mana lagi?"* sampai detik terakhir.
- Kalimat penutup (*"Jadi intinya, kalau grimis, perlu kulkas"*) adalah **jembatan emas** untuk memasukkan produk affiliate secara halus tanpa terasa seperti iklan.

---

## 2. Kerangka Template 8 Beat (±55–60 Detik)

| Beat | Durasi | Fungsi Naratif | Pola Template (Tinggal Isi) |
| :--- | :--- | :--- | :--- |
| **1. Hook Kondisi Mustahil** | 0–5 dtk | Bikin penonton berhenti scroll karena premis aneh + tenang | *"Kalau kamu [bangun tidur / lagi mandi / lagi nugas] terus berubah jadi [makanan/benda], jangan panik."* |
| **2. Aksi Awal Konyol** | 5–9 dtk | Memberi instruksi aneh seolah itu hal wajar | *"[Gerakan fisik aneh] aja ke arah [matahari / kulkas / warung]."* |
| **3. Plot Twist Tokoh Lokal** | 9–17 dtk | Memunculkan tokoh komplek (Pak RT, Bu RW, Satpam) | *"Di sana ada [hewan/benda] lagi [aksi], tapi ternyata itu [benda receh] punya [Tokoh Lokal]."* |
| **4. Transformasi + Fakta Random** | 17–28 dtk | Eskalasi absurd + detail tak relevan (hari/arah) | *"Nah, [Tokoh Lokal] marah, terus berubah jadi [benda elektronik/rumah]. [Detail aneh], padahal hari ini [hari random]."* |
| **5. Larangan + Efek Domino** | 28–40 dtk | Pola "Makanya jangan..." + akibat yang makin jauh | *"Makanya jangan pernah [aksi aneh dengan benda rumah tangga]. Nanti [benda]nya [aksi mustahil], terus daftar jadi [profesi aneh] di [tempat mustahil]."* |
| **6. Validasi Warga Komplek** | 40–49 dtk | Mengajak penonton relate dengan kebiasaan lokal | *"[Ibu-ibu komplek / Anak kos / Bapak-bapak] udah tahu ini dari dulu. Makanya mereka [aktivitas normal] pake [benda random]."* |
| **7. Jembatan Produk Affiliate** | 49–55 dtk | **Slot Produk!** Kesimpulan ngaco yang mengarah ke produk | *"Jadi intinya, kalau [situasi/cuaca/masalah], kamu perlu [NAMA / JENIS PRODUK KAMU]."* |
| **8. Signature Outro + Kartu Produk** | 55–59 dtk | Kalimat penutup ikonik + tampilkan `ProductCard` | *"[Kalimat paradoks, misal: Sampai jumpa minggu kemarin!]"* *(Kartu produk + panah keranjang kuning muncul)* |

---

## 3. Contoh Adaptasi Orisinal untuk Produk Affiliate

### Contoh A: Jualan **Lampu Tidur Proyektor**
1. *"Kalau kamu bangun tidur terus kamarmu berubah jadi dasar laut, jangan panik."*
2. *"Berenang aja ke arah colokan listrik."*
3. *"Di sana ada lele lagi main catur, tapi bidaknya ternyata remote AC punya Pak RT."*
4. *"Nah, Pak RT marah, terus berubah jadi tiang listrik. Lampunya kedip-kedip, padahal ini hari Selasa."*
5. *"Makanya jangan pernah ngecas HP sambil makan kerupuk. Nanti kerupuknya ikutan ngecas, terus buka cabang WiFi di Mars."*
6. *"Anak kos udah tahu ini dari dulu. Makanya mereka belajar UTS pake cahaya kulkas."*
7. *"Jadi intinya, kalau kamar gelap dan mulai ada lele main catur, kamu perlu **Lampu Tidur Proyektor Galaxy**."*
8. *"Sampai jumpa minggu kemarin!"* *(Tampilkan kartu produk + keranjang kuning)*

### Contoh B: Jualan **Kipas Angin Portable**
1. *"Kalau kamu lagi naik motor terus tiba-tiba berubah jadi gorengan, jangan panik."*
2. *"Nggelinding aja ke arah Indomaret."*
3. *"Di sana ada kucing lagi ngitung uang receh, tapi ternyata itu kembalian galon punya Bu RW."*
4. *"Nah, Bu RW marah, terus berubah jadi knalpot racing. Suaranya ngebas, padahal baru jam sembilan pagi."*
5. *"Makanya jangan pernah nyimpen es batu di dalam helm. Nanti helmnya masuk angin, terus minta dikerokin sama tukang parkir."*
6. *"Warga komplek udah tahu ini dari dulu. Makanya mereka ngadem pake tutup panci."*
7. *"Jadi intinya, kalau udara panas dan helm mulai masuk angin, kamu perlu **Kipas Angin Portable**."*
8. *"Sampai jumpa minggu kemarin!"*

---

## 4. Cara Pakai di Proyek Remotion
1. Salin `src/data/baksoEpisode.ts` atau gunakan [src/data/templateEpisode.ts](file:///d:/Anim/aplikasi/tiktok-affiliate-remotion/src/data/templateEpisode.ts) sebagai kerangka kosong.
2. Generate VO baru dengan `edge-tts` (atau suara cloning Vast.ai / Google Colab).
3. Sesuaikan `startSec` dan `endSec` per kalimat lalu render dengan `npm run studio` atau `npm run build:bakso`.
