"""Waktu reveal terkunci ke "dark joke.mp3" (detik VO). Sumber: postproduction/kata_whisper.json, dicek silang cek_waktu.py.
ADEGAN[nama] = (mulai, selesai) potongan VO. KUNCI[nama] = [(root, kontrol, dari, ke, mulai, durasi)].
MUKA[nama] = [(tokoh, sebelum, sesudah, waktu)]. KATA[nama] = (kata punchline, awal kata)."""
ADEGAN = dict(galian=(0, 12.10), loak=(12.10, 22.68), makam=(22.68, 31.22), lemari=(31.22, 38.53), bayi=(38.53, 52.76),
              napas=(52.76, 59.42), kopi=(59.42, 69.85), makan=(69.85, 79.24), hutan=(79.24, 88.35))
KATA = dict(galian=("terus!", 7.72), loak=("rongsok", 19.62), makam=("tempat", 30.36), lemari=("nyariin", 37.56), bayi=("selamat", 45.92),
            napas=("2%", 58.50), kopi=("lambung", 68.86), makan=("teriak-teriak", 78.20), hutan=("sendirian", 86.24))
KUNCI = dict(
    galian=[("KARPET_Root", "reveal", 0, 1, 7.72, .50)],
    loak=[("LOAK_SET_Root", "poster", 0, 1, 13.54, .30), ("LOAK_SET_Root", "reveal", 0, 1, 19.62, .30)],
    makam=[("MAKAM_Root", "reveal", 0, 1, 30.36, .30), ("MAKAM_Root", "lampu", 0, 1, 30.50, .20)],
    lemari=[("LEMARI_Root", "turus", .25, 1, 31.34, 6.0), ("LEMARI_Root", "reveal", 0, 1, 37.56, .35)],
    bayi=[("DETAK_Root", "datar", 0, 1, 45.92, .10), ("BOKS_Root", "reveal", 0, 1, 45.92, .40), ("BOKS_Root", "halo", 0, 1, 46.40, .90)],
    napas=[("NAPAS_Root", "reveal", 0, 1, 58.50, .15), ("NAPAS_Root", "pompa", .9, 0, 58.50, .30), ("HP_Root", "cas", 0, 1, 58.50, .05)],
    kopi=[("TOPLES_Root", "isi", 1, .25, 61.92, 6.0), ("TOPLES_Root", "reveal", 0, 1, 68.86, .30)],
    makan=[("MEJA_Root", "dingin", 0, 1, 75.78, .30), ("MEJA_Root", "reveal", 0, 1, 78.20, .35)],
    hutan=[("GAL_Root", "samar", 1, 0, 86.24, .35), ("GAL_Root", "lampu", 0, 1, 86.24, .35)])
MUKA = dict(loak=[("BAPAK", "neutral", "kaget", 19.80)], bayi=[("BAPAK", "senyum", "kaget", 46.10)],
            kopi=[("BAPAK", "senyum", "kaget", 69.00), ("TAMU", "ketawa", "kaget", 69.05)],
            makan=[("BAPAK", "neutral", "ketawa", 78.35)], hutan=[("BAPAK", "neutral", "kaget", 86.45)])
SEMBUNYI = dict(hutan=(("SEKOP_D", "SEKOP_G", "SEKOP_L", "SEKOP_P"), 86.24))   # baru dirender mulai detik ini
