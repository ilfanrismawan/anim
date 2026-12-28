"""Daftar sticker langganan v2 (20 Des 2026).

Tokoh dari Assets/characters/CHR_Seri.blend (lihat Assets/dokumen/karakter/README.md).
Teks dari Assets/dokumen/kamus-dihijiin.md (kata terbukti + kalimat khas di bible).

Tokoh clay (API foto-bertiga/scripts/build_characters.py):
  chr: MANEH | JULE (blonde) | JULEK (kerudung) | ASEP | INDUNG
  expr, pose, fx seperti build_characters (ASEP punya expr tidur/kosong, fx coret_*)
Tokoh ber-rig:
  chr: ABEL | WOWO | SUNDEL | KUNTI | MIE
  props = properti di <CHR>_Root (blink, smile, mouth_open, ...), action = pose action
"""
STICKERS = [
    # --- Maneh (wakil penonton, headset)
    dict(id="01_innamaa", chr="MANEH", expr="kaget", pose="shock", fx=["sweat", "headset"], text="INNAMAA\nSYUDUDUU!!"),
    dict(id="02_siapaha", chr="MANEH", expr="kaget", pose="push_left", fx=["headset"], text="Siapaha nu\ndi tengah?!"),
    dict(id="03_sssst", chr="MANEH", expr="neutral", pose="whisper", fx=["headset"], text="Sssst...\naya nu ngadenge"),
    dict(id="04_bahas_naon", chr="MANEH", expr="ketawa", pose="photo_pose", fx=["headset"], text="Besok aing\nbahas naon lagih?"),
    dict(id="05_kenaha", chr="MANEH", expr="marah", pose="scold", fx=["headset"], text="KENAHA?!"),
    # --- Jule blonde (si pemicu)
    dict(id="06_sakali_again", chr="JULE", expr="ketawa", pose="jule_finger_up", fx=["finger_up", "headset", "eyebag2"],
         text="Sakali\nagain."),
    dict(id="07_hiji_deui", chr="JULE", expr="cemberut", pose="jule_protest", fx=["headset"], text="Hiji deui, atuh.\nTangung."),
    # --- Jule kerudung (mitos)
    dict(id="08b_emung", chr="JULEK", expr="cemberut", pose="jule_protest", text="Ih, EMUNG!"),
    dict(id="08c_juga_teu_mau", chr="JULEK", expr="cemberut", pose="push_left", text="Dia juga\nteu mau."),
    dict(id="08_kacenah", chr="JULEK", expr="jule_pout", pose="jule_finger_up", fx=["finger_up"], text="Kacenah..."),
    # --- Asep Stum (si korban tetap)
    dict(id="09_kenaha_aing", chr="ASEP", expr="kaget", pose="shock", fx=["sweat", "coret_kumis", "coret_kacamata"],
         text="Kenaha\naing deui?"),
    dict(id="10_teu_apa", chr="ASEP", expr="kosong", pose="idle",
         fx=["coret_alis", "coret_jenggot", "coret_kumis", "coret_pipi"], text="Teu apa-apa..."),
    dict(id="11_pusieur", chr="ASEP", expr="marah", pose="scold", fx=["sweat"], text="PUSIEUR."),
    # --- Abel Gehu (si tidur duluan, Arab dari igauan)
    dict(id="12_al_mauzu", chr="ABEL", action="POSE_Pegang", props=dict(blink=1.0, smile=0.15, mouth_open=0.35),
         text="Al-mauzu ashfaru\nwa ladziidzun..."),
    dict(id="13_ngantunduh", chr="ABEL", action="POSE_Pegang", props=dict(blink=0.65, smile=0.0, mouth_open=0.6, brow_up=0.0),
         text="Ngantunduh..."),
    # --- Indung (twist + ngomel)
    dict(id="14_carekin", chr="INDUNG", expr="marah", pose="scold", text="DICAREKIN!!"),
    dict(id="15_indungmu", chr="INDUNG", expr="neutral", pose="scold", text="Ternyata\nindungmu."),
    dict(id="15b_kenaha_gitu", chr="INDUNG", expr="kaget", pose="shock", fx=["sweat"], text="Kenaha bisa\ngitu?"),
    dict(id="16_mamah_oge", chr="INDUNG", expr="ketawa", pose="laugh", text="Mamah ogé\nbaheula dicarekin."),
    # --- Pak Wowo (penjual bubur galak)
    dict(id="17_bubur_lemu", chr="WOWO", action="POSE_Galak", props=dict(galak=1.0, frown=0.8, mouth_open=0.5, asap_kuping=1.0),
         text="Bubur lemu\npunya Pak Wowo!"),
    dict(id="18_ambek", chr="WOWO", action="POSE_Galak", props=dict(marah=1.0, galak=1.0, mouth_open=1.0, asap_kuping=1.0, asap_fase=0.5),
         text="AMBEK!!"),
    # --- hantu baddie
    dict(id="19_sieunin", chr="SUNDEL", action="POSE_Baddie", props=dict(creepy_smile=1.0, blink=0.2, look_x=0.0),
         text="Sieunin ah~"),
    dict(id="20_hihihi", chr="KUNTI", action="POSE_Baddie.001", props=dict(creepy_smile=1.0, mouth_open=0.5, blink=0.35),
         text="Hihihi..."),
    # --- Maneh mie ayam (episode khusus)
    dict(id="21_kumana", chr="MIE", action="POSE_Bingung", props=dict(panic=1.0, worry=1.0, mouth_open=0.7, sweat=1.0, noodle_shock=1.0),
         text="Kumana\nieu?!"),
]
