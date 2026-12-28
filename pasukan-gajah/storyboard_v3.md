# Pasukan Gajah v3: cerita visual tanpa kata, 38 detik

Status: **alur disetujui, menunggu persetujuan lembar gambar** (28 Des 2026). Tanpa VO, dialog, subtitle, atau teks. Hanya gambar, suara, dan ambience. Aturan tampilan zaman, larangan penggambaran nabi, dan tanpa gore dari `storyboard.md` tetap berlaku.

## Formula cerita
| Babak | Isi |
|---|---|
| Tujuan | pasukan mau merobohkan Ka'bah dengan rantai yang ditarik gajah |
| Taruhan | penduduk pergi, tidak ada yang menjaga |
| Penghalang | gajahnya sendiri menolak maju |
| Balik arah | langit dipenuhi burung |
| Akibat | pasukan hancur, pemimpinnya kalah |
| Penyelesaian | Ka'bah utuh, penduduk kembali |

## Tiga benda yang membawa cerita
1. **Rantai besi** di leher gajah = niat merobohkan. Tegang di awal, tergeletak putus dari gajahnya di akhir.
2. **Panji merah** = Abrahah. Berkibar di awal, rebah saat kalah, terseret pergi di akhir.
3. **Cincin pintu Ka'bah**: dilepas saat ditinggalkan, digenggam lagi saat kembali.

## Shot
| Shot | Detik | Gambar | Yang dipahami penonton | Status |
|---|---|---|---|---|
| A | 0-4 | Rantai besi raksasa terseret di pasir. Kamera naik mengikuti rantai ke leher gajah, lalu melewati bahunya: pemimpin berjubah merah dengan panji merah, pasukannya, dan Ka'bah kecil sendirian di depan | Mereka datang mau merobohkan itu | baru |
| S02 | 4-7 | Penduduk meninggalkan Ka'bah | Tidak ada yang melawan | render ulang (kabut), dipotong |
| S03 | 7-10 | Tangan melepas cincin pintu | Orang terakhir pun pergi | klip lama, dipotong |
| B | 10-17 | Satu gambar lebar dari samping, Ka'bah di ujung kiri. Panji merah diayun maju, rantai menegang, gajah **berlutut**. Ditarik, tetap diam. Diputar ke arah sebaliknya, dia langsung berjalan. Diputar lagi ke Ka'bah, dia berlutut lagi | Gajahnya menolak, khusus ke arah Ka'bah | baru |
| S04 | 17-18,5 | Mata gajah, tenang | Dia sadar | potongan akhir klip lama |
| S05 | 18,5-22 | Langit dipenuhi burung, prajurit terpaku | Keadaan berbalik | klip lama, dipotong |
| S06A | 22-24,5 | Terbang bersama kawanan, batu dilepas | Serangan dari yang paling kecil | klip lama, dipotong |
| S06B | 24,5-28 | Debu meledak, panji merah rebah | Pemimpinnya kalah | klip lama |
| C | 28-31 | Rantai tergeletak di depan kamera. Di kejauhan segelintir orang memikul tandu, panji merah robek terseret, menjauh dari Ka'bah | Dia pulang kalah | baru |
| S07 | 31-33,5 | Daun kering remuk di atas perisai, Ka'bah utuh di belakang | Gambaran Al-Qur'an 105:5 | klip lama, dipotong |
| D | 33,5-38 | Bingkai sama persis dengan S03, cahaya pagi. Tangan yang sama kembali menggenggam cincin. Kamera mundur: Ka'bah utuh dan penduduk sudah kembali | Selesai: Ka'bah selamat | baru |

## Batas dan catatan
- Tanpa kata, penonton tidak akan tahu nama Abrahah, Abdul Muthalib, atau alasan serangannya. Itu ditaruh di caption.
- Gereja, unta, percakapan, dan kelahiran Nabi dari v2 dibuang karena tidak terbaca tanpa kata.
- Shot A dan B menaruh pasukan dan Ka'bah dalam satu gambar. Menurut riwayat pasukan berhenti di Al-Mughammas, di luar Makkah; jaraknya dipadatkan supaya tujuannya terbaca.
- Abrahah hanya tampak dari belakang.

## Pekerjaan
| Bagian | Jumlah |
|---|---|
| Shot baru | A 240, B 420, C 180, D 270 = 1.110 frame |
| Render ulang | S02 180 frame |
| Dipotong dari frame yang sudah ada | S03, S04, S05, S06A, S06B, S07 |
| Model baru | rantai, jubah merah, tandu |
| Suara | disusun ulang ke waktu baru; rantai terseret dan menegang, langkah pulang, pagi di Makkah |

## Dasar
Tafsir Ibnu Katsir (ringkas), Al-Fil 1-5, https://quran.com/al-fil/3/tafsirs/en-tafisr-ibn-kathir: rencana rantai dari tiang Ka'bah ke leher gajah, gajah berlutut ke arah Makkah tapi berjalan ke arah lain, cincin pintu, penduduk ke gunung, burung dan batu, Abrahah dibawa pulang lalu mati. Tandu, jubah merah, dan panji merah adalah rekonstruksi visual kami.

## QC cerita
- Konflik di frame 1: rantai dan gajah, lalu targetnya terlihat sebelum detik 4.
- Setiap shot dipicu shot sebelumnya: mau dirobohkan, maka ditinggalkan, tapi gajah menolak, lalu burung datang, maka pasukan kalah, maka penduduk kembali.
- Ending membalas pembuka: rantai (A ke C), panji (A ke S06B ke C), cincin (S03 ke D).
- **Uji wajib sebelum render penuh:** lembar gambar 11 shot harus bisa dipahami tanpa penjelasan.

## Catatan pembuatan (28 Des 2026)
- Alur disetujui pemilik. Lembar gambar: `qa/lembar_v3.png`; **render penuh menunggu persetujuan**.
- Shot B dipecah menjadi B1 (berlutut), B2 (diputar, berjalan), B3 (berlutut lagi) dengan kamera yang sama. Dua putaran 180 derajat dalam 7 detik terlalu cepat untuk gajah.
- Shot D dipecah menjadi D1 (tangan di cincin) dan D2 (kamera mundur, penduduk kembali).
- Kode: `scripts/shots_v3.py`, dijalankan lewat `scripts/shots.py -- --shot A|B1|B2|B3|C|D1|D2`. S02 dipakai frame 121-300.
- S07 dipotong dari detik ±2 supaya Ka'bah di latar sempat terlihat.
