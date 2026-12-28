# Desain karakter: Kunti Baddie (kuntilanak)

**Satu kalimat:** kuntilanak yang outfit-nya paling niat se-tongkrongan arwah, tapi tetap melayang, tetap ketawa "hihihi".

Supaya tidak kembar dengan Sundel Baddie (merah ceri + jaket kulit), Kunti memakai palet **monokrom putih–hitam–perak–mutiara** dengan aksen mata merah.

| Bagian | Baddie | Tetap kunti |
|---|---|---|
| Kulit | Glass skin porselen: blush pink tinggi di apel pipi + ujung hidung, contour lembut, highlighter tulang pipi/batang hidung (ref. makeup IG/Douyin, 18 Des) | Tetap pucat porselen |
| Mata | Fox-eye almond (sudut luar naik), eyeshadow coklat-taupe hangat, liner hitam wing tajam naik, bulu mata wispy tebal + bulu bawah; alis tebal tegas melengkung di 2/3 | Softlens merah; `eye_glow` membuatnya menyala |
| Bibir | Overline penuh, mauve-nude glossy, cupid's bow jelas, sudut netral (pouty) | `creepy_smile` = senyum lebar "hihihi" dengan taring kecil |
| Rambut | Money piece putih di depan | Hitam lurus sangat panjang sampai betis; `hair_cover` menjatuhkan rambut menutupi wajah |
| Baju | Crop top putih berkerah tegak + bustier satin bertali hitam (list hitam di bawah), lengan lonceng chiffon berumbai; perut terlihat (±12 cm), pusar kelihatan dengan tindik pusar perak + mutiara jatuh | Rok putih (sabuk hitam tepat di bawah pusar) panjang menutupi kaki, ujung compang-camping & kusam |
| Kaki | | Tidak terlihat; `levitate` mengangkat tubuh sampai 45 cm |
| Aksesori | Choker mutiara + liontin salib kecil, anting mutiara, untaian mutiara di pinggul, cincin perak | Kuku stiletto hitam sangat panjang, melati di rambut & korset (bau melati) |

Batas: atasan crop tapi tetap tertutup (kerah tegak, lengan panjang, hanya perut yang terlihat), tidak sensual, tanpa gore, tanpa jumpscare.

## File dan kontrol

- Aset: `assets/kunti_baddie/CHR_Kunti_Baddie.blend`, append collection `CHR_Kunti_Baddie`. Tekstur sudah di-pack.
- Pose (armature `KUNTI_Rig`): `POSE_Baddie` (default: tangan di pinggang + pamer kuku), `POSE_Melayang` (tangan terjulur lemas, kepala miring), `POSE_Netral`.
- Bangun ulang + render QA: `bash scripts/run_char.sh kunti`. Hasil QA: `qa/kunti_baddie/`.
- Skrip: `build_kunti_baddie.py`, `kunti_face.py` (bentuk mata/alis/bibir), `paint_kunti_textures.py` (makeup & softlens), `kunti_poses.py`.

Semua ekspresi adalah custom property di `KUNTI_Root`, bisa langsung di-keyframe:

| Property | Guna |
|---|---|
| `blink` 0..1 | 0 melotot, 0.42 tatapan sayu default, 1 tertutup |
| `eye_glow` 0..1 | Iris merah menyala (hanya iris, sklera tetap putih) |
| `creepy_smile`, `mouth_open`, `brow_angry` 0..1 | Ketawa "hihihi", bicara, marah |
| `look_x`, `look_y` -1..1 | Lirikan |
| `hair_cover` 0..1 | Rambut depan turun menutupi wajah, mata merah mengintip dari celah |
| `hair_sway`, `skirt_sway` -1..1 dan `hair_float` 0..1 | Gerak rambut dan gaun |
| `levitate` 0..1 | Melayang 0–45 cm (menggerakkan `KUNTI_Rig`) |

Batas saat ini: rambut & gaun belum disimulasi, jadi pose lengan ekstrem ke belakang bisa menembus rambut. Untuk melayang naik-turun, keyframe `levitate` pelan (gerak sinus 1,5–2 dtk).
