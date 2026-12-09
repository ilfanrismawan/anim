# Listen Check — VO Continuity

- Audio: `vo_continuity.mp3`
- Durasi hasil dekode: 63,71 detik.
- Transkripsi awal: faster-whisper small, Indonesian, CPU int8, word timestamps.
- SRT kata per kata sudah memakai timestamp kata dari audio. Ejaan jelas dibersihkan, tetapi periksa poin berikut sambil mendengar rekaman karena pengenal suara kurang pasti pada beberapa frasa Sunda:

| Waktu | Hasil transkrip sementara | Perlu dicek |
|---|---|---|
| 0:05–0:06 | “Adegan karek saja selesai.” | Pastikan “karek” memang kata yang diucapkan. |
| 0:07–0:10 | “Kru wardrobe ngangkat hape keur mengambil foto continuity maneh.” | Pastikan “keur” dan “continuity” sesuai ucapan. |
| 0:22–0:25 | “Saat itu, belum aya yang menjelaskan alasannya.” | Pastikan kata “aya” terdengar jelas. |
| 0:31–0:34 | “Maneh sempet nyangka, eta aya masalah dengan maneh.” | Frasa ini paling tidak pasti; dengarkan ulang dan koreksi SRT bila berbeda. |
| 0:46–0:50 | “Maneh nanti bercerita ngeliat bentuk berwarna abu-abu di belakangna.” | Pastikan “nanti” dan struktur kalimatnya; Whisper bisa keliru di pergantian bahasa. |
| 0:50–0:52 | Reaksi yang dimaksud “INNAMAA SYUDUDUU!!” | SRT dinormalisasi ke ejaan meme channel; pastikan bunyi aktual memang ad-lib ini. |
| 0:55–0:58 | “Kita tuh bisa mastikeun apa yang sebenarnya tampak di foto itu.” | Pastikan kata Sunda “mastikeun” (Whisper menangkap “mestiin”). |

**Catatan:** hasil ini tidak menangkap kalimat Arab random terpisah; yang terdeteksi hanya beat reaksi. Jika rekaman memang tidak memuat kalimat Arab tersebut, tambahkan VO pickup setelah disclaimer dan sebelum pertanyaan akhir, lalu perbarui SRT dari audio final. Subtitle mengikuti audio, bukan naskah Indonesia sebelumnya.

## Pengecekan ulang — 8 Des 2026 (faster-whisper medium, id/su/ar)

Backup SRT lama: `vo_continuity_word_by_word.v1_backup.srt`. Perubahan di `../../vo_continuity_word_by_word.srt`:

| Waktu | Sebelumnya | Sekarang | Status |
|---|---|---|---|
| 0:08,8 | "ke" | "keur" | Medium menangkap "ker"; cocok dengan naskah. |
| 0:55,2 | "Kita **tuh** bisa mastikeun" | "Kita **teu** bisa mastiin" | **WAJIB dengar ulang.** Medium tetap menangkap "tuh bisa". Kalau memang "tuh bisa", artinya terbalik ("kita bisa memastikan"), dan klaim ini salah. Solusinya: potong kalimat ini di CapCut atau rekam pickup "Kita teu bisa mastiin…". |
| 0:58,9–1:00,1 | (tidak ada) | "Aina miftahus-sayyaroh?" | Kalimat Arab random **ada** di rekaman: أَيْنَ مِفْتَاحُ السَّيَّارَةِ؟ (*aina miftāḥus-sayyārah?*, "kunci mobil di mana?"). Teks layar: tulisan Arab berharakat + cara baca. Pickup tidak perlu. |
| 0:31,6 | "sempet nyangka" | tetap | Medium menangkap "ngira". Dengar ulang. |
| 0:32,7 | "aya" | tetap | Medium menangkap "ayam" (kemungkinan "aya" + "m" dari "masalah"). |

Catatan jarak: beat "INNAMAA SYUDUDUU!!" di 0:50,6, kalimat Arab di 0:58,9, berjarak ±8 dtk. Ini sudah memenuhi aturan jarak.
