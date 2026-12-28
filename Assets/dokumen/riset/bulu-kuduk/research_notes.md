# Catatan riset: Bulu kuduk berdiri (verifikasi 28 Nov 2026)

Asal topik: `Assets/dokumen/riset/horror-topics/topic_candidates.json`, id `bulu-kuduk`, skor 4,49 (cadangan di `Assets/dokumen/NEXT_VIDEO_PLAN.md`).
Validasi `validate_research.py`: 13 klaim, 0 error, 1 warning. Warning itu memang disengaja karena c10 masih `unverified` dan **tidak dinarasikan**.

## Sumber yang benar-benar dibaca
| ID | Sumber | Cara baca | Dipakai untuk |
|---|---|---|---|
| s01 | Harvard Health, Shmerling (2 Okt 2020) | Halaman penuh | Otot arrectores pilorum, saraf simpatik, pemicu (paling sering dingin, lalu takut, kagum, bangga, musik), hewan terlihat lebih besar, udara terjebak, fungsinya "tidak jelas" pada manusia |
| s02 | Harvard Gazette, Lau (20 Jul 2020), berita tentang Shwartz dkk. 2020 | Halaman penuh | Pada mencit: saraf simpatik, otot, dan sel punca folikel saling terhubung. Dingin sebentar membuat merinding, dingin lama memicu tumbuh rambut baru |
| s04 | Wikipedia "Goose bumps" (oldid 1381910468) | Halaman penuh (sekunder, ada banner kurang rujukan medis) | Struktur otot, contoh hewan bersitasi (simpanse, tamarin, landak), Darwin 1872 soal sisa refleks, laporan merinding pribadi tidak selalu sama dengan piloereksi yang terukur |
| s05 | KlikDokter, dr. Dyan Mega Inderawati (2017) | Halaman penuh | Mitos merinding = hantu, adrenalin, fungsi "mantel" pada hewan |
| s06 | CNBC Indonesia (1 Agu 2026), mengutip dr. Yeni Quinta Mondiani (IPB) | Halaman penuh | Mitos "sinyal gaib", amigdala sebagai alarm, petunjuk samar di tempat seram, warning medis |
| s07 | detikInet (24 Jun 2025) | Halaman penuh | Saraf simpatik, adrenalin, hewan mengembang supaya terlihat besar, contoh lagu kebangsaan |

## Gagal dibaca
- **Shwartz dkk. 2020, *Cell* (s03)**: PubMed terhalang cookie gate dan PMC7540726 terhalang reCAPTCHA. Isinya hanya diketahui dari ringkasan pencarian dan berita Harvard Gazette, sehingga status c09 `qualified` (khusus mencit).
- **Heathers dkk. 2018, *PeerJ* (s08)**: peerj.com 403 dan PMC 403/reCAPTCHA. c10 (bisa merinding sengaja) tetap `unverified`.
- NIH Research Matters "What goosebumps are for": 403.

## Keputusan editorial
- **Inti cerita:** yang membuat bulu kuduk berdiri adalah otot kecil yang digerakkan "alarm" tubuh, bukan sesuatu dari luar. Ini sisa refleks dari nenek moyang berbulu, yang pada kucing berguna supaya terlihat besar dan tetap hangat.
- **Sikap naskah:** sama seperti kélong wewe, naskah tidak mengejek keyakinan gaib maupun agama. Cukup menunjukkan bahwa "nu ngangkat bulu kuduk teh awak maneh sorangan".
- **Adrenalin:** sumber populer menyebut adrenalin. Secara fisiologi, saraf simpatik melepas norepinefrin langsung ke otot. VO cukup menyebut "alarm/siaga" atau "adrenalin", tanpa istilah teknis.
- **Fakta mencit (c09)** tidak dipakai karena pemilik channel memutuskan **tanpa Part 2** (28 Nov 2026). Klaimnya tetap disimpan untuk cadangan. Kalau suatu saat dipakai, wajib disebut "di mencit" dan jangan dijadikan klaim obat botak.
- **Tidak dinarasikan:** c10 (merinding sengaja, belum terverifikasi), c13 (warning medis, cukup taruh di caption atau komentar), dan klaim "merinding akan hilang beberapa abad lagi" (spekulasi).
- **Uji "aku pernah!":** lolos. Hampir semua orang pernah merinding di tempat sepi, saat nonton horor, atau saat dengar lagu.

## Usulan alur (draf, BELUM naskah final, target 45–50 dtk)
| Waktu | Beat | Klaim |
|---|---|---|
| 0–2 | Close-up makro tengkuk: bulu-bulu tiba-tiba berdiri. Teks hook: "Merinding = aya jurig?" | c01 |
| 2–8 | POV: "Maneh pernah ujug-ujug merinding pas sorangan di kamar?" lalu beat reaksi (maksimal 1) | c01, c11 |
| 8–18 | Fly-through mikro ke dalam kulit: otot kecil mengerut dan menarik rambut, kulit jadi bintil | c02, c03 |
| 18–26 | Sinyal mengikuti saraf dari otak (alarm) ke otot. Re-hook: "nu marentah teh lain jurig, tapi otak maneh" | c04, c11 |
| 26–36 | Match-cut ke kucing ketakutan yang mengembang terlihat besar, lalu udara hangat terjebak | c06, c07 |
| 36–44 | Kembali ke manusia: bulu kita tipis, jadi refleks ini cuma "sisa warisan" | c08 |
| 44–50 | Loop ke tengkuk di awal yang ternyata cuma sebatang rambut dan satu otot kecil. Janji lanjutan: "Part 2: merinding bisa numbuhin rambut?" | c12, c09 |

Kalimat Sunda dan gaya "dihijiin" di atas hanya draf. **Wajib dicek pemilik channel (penutur Sunda)** sebelum VO direkam.

## Aset yang bisa dipakai ulang (perlu dicek pada fase aset)
- `SET_bedroom` dan `CHR_kid` dari `video/ketindihan/` untuk beat kamar malam.
- `ASSET_brain_stylized` untuk beat sinyal alarm.
- Aset baru: potongan kulit/folikel/otot arrector pili (cutaway), kucing low-poly.
