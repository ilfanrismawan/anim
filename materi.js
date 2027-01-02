// Isi kursus. Sumber: Assets/dokumen/belajar-cerita/kursus-cerita-dan-karakter.md
// Jangan ganti "k" pada latihan: itu kunci tempat tulisan tersimpan.
const FASE = [
  ["Fondasi", [1, 2, 3]],
  ["Karakter", [4, 5, 6, 7]],
  ["Penyampaian", [8, 9, 10]],
  ["Karya", [11, 12]],
];

const MINGGU = [
  {
    n: 1, j: "Pilihan yang punya akibat",
    inti: "Kejadian <b>menimpa</b> tokoh. Cerita dimulai saat tokoh <b>memilih</b>, lalu harus hidup dengan akibatnya.",
    banding: [["Kejadian", "Hujan deras membanjiri rumah Asep."], ["Cerita", "Asep membolongi tembok supaya rumahnya surut, dan airnya masuk ke rumah Abel."]],
    kasus: [
      ["Erwin, Attack on Titan", "Erwin ingin sampai ke ruang bawah tanah untuk membuktikan teori ayahnya. Saat tujuan itu sudah dekat, pasukannya terjepit. Ia memimpin serangan bunuh diri supaya Levi punya peluang, lalu gugur tanpa melihat jawabannya. Akibatnya berlanjut: Levi harus memilih Erwin atau Armin.", "Pilihan terberat datang tepat saat keinginan hampir tercapai."],
      ["Naskah Anda: live-uji-nyali", "Asep punya bahan pilihan: terus live atau keluar. Namun ia tidak tahu ada bahaya, jadi baginya itu bukan pilihan.", "Tokoh harus tahu apa yang dipertaruhkan saat ia memilih."],
    ],
    uji: [
      { q: "Mana yang sudah menjadi pilihan, bukan sekadar kejadian?", o: [
        ["Listrik padam saat Asep sedang live.", 0, "Ini menimpa Asep. Ia belum memutuskan apa-apa."],
        ["Asep melihat sosok di belakangnya, lalu tetap live karena penontonnya naik.", 1, "Ia tahu bahayanya, punya alasan untuk bertahan, dan harus menanggung akibatnya."],
        ["Sosok itu muncul dan Asep kaget.", 0, "Kaget itu reaksi. Pilihan baru muncul setelah ia memutuskan bertahan atau pergi."]] },
      { q: "Pilihan Asep dibalik, tetapi kelanjutan ceritanya tetap sama. Apa artinya?", o: [
        ["Ceritanya konsisten.", 0, "Justru sebaliknya: keputusan tokoh tidak berpengaruh."],
        ["Pilihannya palsu.", 1, "Kalau dua keputusan berujung sama, tokohnya hanya penumpang."],
        ["Takdirnya kuat.", 0, "Cerita tentang takdir pun butuh pilihan yang mengubah makna atau harganya."]] },
    ],
    latihan: [
      { k: "bedah", l: "Bedah satu film atau episode", d: "Tulis tiga pilihan tokoh utamanya, akibat masing-masing, dan apa yang terjadi kalau pilihannya dibalik.", r: 7 },
      { k: "adegan", l: "Tulis ulang satu momen live-uji-nyali", d: "Kali ini Asep sudah melihat sosoknya, dan penontonnya sedang naik tajam.", t: 150, r: 9 },
    ],
    lulus: "Saat pilihan Asep dibalik, kelanjutan ceritanya ikut berubah.",
  },
  {
    n: 2, j: "Sebab-akibat",
    inti: "Uji sambungan antar kejadian. Kalau cuma bisa disambung <b>“lalu”</b>, hubungannya lemah. Cari <b>“karena itu”</b> atau <b>“tetapi”</b>.",
    banding: [["Lemah", "Keran bocor, lalu listrik mati, lalu ada hantu."], ["Kuat", "Keran bocor, karena itu Asep mencopotnya, tetapi airnya kena sekring, karena itu listrik mati."]],
    kasus: [
      ["Marlin, Finding Nemo", "Marlin kehilangan istrinya dan hampir semua telurnya. Karena itu ia terlalu melindungi Nemo. Karena itu ia mempermalukan Nemo di depan temannya. Karena itu Nemo nekat berenang ke perahu dan tertangkap.", "Usaha Marlin menjaga anaknya ikut menyebabkan anaknya hilang."],
      ["Naskah Anda: murid-les-palsu", "Pelaku memakai koper untuk membuang bukti, tetapi kopernya bocor, jadi sopir menelepon polisi. Alat untuk menutupi kejahatan malah membongkarnya.", "Rantai ini lebih kuat daripada rantai lelucon di gali-terus."],
    ],
    sambung: {
      q: "Pilih sambungan yang paling tepat.",
      awal: "Jule mengarang cerita hantu supaya teman-temannya tidak pulang.",
      a: [["karena itu", "Semua orang takut keluar dan tetap tinggal."], ["tetapi", "Abel yang ketakutan menelepon ibunya untuk dijemput."], ["karena itu", "Jule menyembunyikan HP Abel."], ["tetapi", "HP itu berdering dari ruangan yang tidak pernah dimasuki siapa pun."]],
    },
    latihan: [
      { k: "rantai", tipe: "rantai", l: "Rantai delapan kejadian", d: "Semua sambungan memakai “karena itu” atau “tetapi”.", n: 8 },
      { k: "ulah", l: "Kejadian yang disebabkan tokohnya sendiri", d: "Sebut minimal empat nomor dan tindakannya.", r: 3 },
    ],
    lulus: "Menghapus satu kejadian di tengah membuat kejadian sesudahnya tidak mungkin terjadi.",
  },
  {
    n: 3, j: "Isi kepala tokoh",
    inti: "Luka melahirkan <b>keyakinan keliru</b>, keyakinan melahirkan keinginan, keinginan membuka cacatnya. Keyakinan yang bagus <b>pernah terbukti benar</b>. Kalau jelas bodoh sejak awal, tokohnya terasa bodoh juga.",
    kasus: [
      ["Reiner, Attack on Titan", "<b>Luka:</b> ayahnya menolak dia dan ibunya. <b>Keyakinan:</b> “Kalau jadi pahlawan, aku layak dicintai.” <b>Want:</b> diakui. <b>Cacat:</b> memaksa misi berlanjut walau sudah gagal. <b>Need:</b> mengakui perbuatannya tanpa bersembunyi di balik peran.", "Setiap bagian menyebabkan bagian berikutnya."],
      ["Lembar Anda: Asep", "Pernah ditepuktangani karena membetulkan kipas, lalu mengejar momen itu: “kalau makin parah, berarti kurang serius beresinnya”. Yang belum ada: kejadian yang membuat keyakinan itu terlihat benar sekali lagi.", "Biarkan keyakinannya menang dulu sebelum dihancurkan."],
    ],
    uji: [
      { q: "Keyakinan keliru mana yang paling berguna untuk cerita?", o: [
        ["“Aku jahat.”", 0, "Ini label. Belum menjelaskan keputusan apa yang akan ia ambil."],
        ["“Kalau aku berhenti membantu, orang-orang akan pergi.”", 1, "Masuk akal, bisa terbukti benar sesekali, dan langsung mengatur tindakan."],
        ["“Aku harus lebih sabar.”", 0, "Ini lebih mirip need, hal yang perlu ia pelajari."]] },
      { q: "Asep ingin diandalkan. Adegan awal apa yang paling membantu?", o: [
        ["Asep gagal membetulkan kipas dan ditertawakan.", 0, "Ini menunjukkan sakitnya, tetapi belum membuat kita mengerti kenapa ia mengulanginya."],
        ["Asep menjelaskan masa kecilnya.", 0, "Penjelasan memberi informasi, bukan pengalaman."],
        ["Asep membetulkan kipas dan satu kelas bertepuk tangan.", 1, "Kita merasakan hadiahnya, jadi paham kenapa ia ketagihan."]] },
    ],
    latihan: [
      { k: "luka", tipe: "baris", l: "Luka", d: "Kejadian yang membentuk dia." },
      { k: "keliru", tipe: "baris", l: "Keyakinan keliru", d: "Satu kalimat dengan suaranya sendiri." },
      { k: "want", tipe: "baris", l: "Want", d: "Yang ia kejar; harus bisa difoto." },
      { k: "cacat", tipe: "baris", l: "Cacat", d: "Kelemahan yang menimbulkan masalah." },
      { k: "need", tipe: "baris", l: "Need", d: "Yang sebenarnya perlu ia pahami." },
      { k: "adeganluka", l: "Adegan luka", d: "Rahasia, tidak perlu masuk cerita. Tulis sebagai adegan, bukan ringkasan.", t: 300, r: 10 },
      { k: "berhasil", l: "Adegan saat keyakinannya berhasil", d: "Jangan sebutkan keyakinannya.", t: 200, r: 9 },
    ],
    lulus: "Pembaca bisa menebak keyakinannya dari adegan terakhir tanpa Anda sebutkan.",
  },
  {
    n: 4, j: "Pilihan yang mahal",
    inti: "“Menolong teman atau tidak” terlalu mudah. Pilihan menekan kalau kedua sisinya <b>berharga</b>, tidak bisa diambil <b>dua-duanya</b>, waktunya <b>terbatas</b>, dan harganya <b>tidak bisa dibatalkan</b>.",
    kasus: [
      ["Robin, One Piece", "Robin yakin keberadaannya membawa celaka. Saat kru yang ia sayangi diancam, ia menyerahkan diri. Kru lalu membakar bendera Pemerintah Dunia, sehingga musuh Robin menjadi musuh mereka juga. Baru setelah itu ia berani berkata bahwa ia ingin hidup.", "Kalimatnya sederhana. Yang membuatnya kuat adalah pilihan dan harga sebelumnya."],
    ],
    uji: [
      { q: "Mana pilihan yang paling menekan bagi Deyan?", o: [
        ["Menolong teman atau pulang tidur.", 0, "Jawabannya terlalu jelas. Sisi kedua hampir tidak berharga."],
        ["Mematikan stream yang akhirnya ramai atau membiarkan temannya terjebak.", 1, "Yang satu mimpinya, yang satu temannya. Ia kehilangan sesuatu apa pun pilihannya."],
        ["Dikejar hantu atau dikejar kuntilanak.", 0, "Dua-duanya sama buruk, jadi tidak menunjukkan nilai tokohnya."]] },
      { q: "Di tengah pilihan berat, muncul orang yang menyelesaikan semuanya. Apa yang rusak?", o: [
        ["Tidak ada, penonton lega.", 0, "Leganya sebentar, tetapi kita tidak pernah tahu siapa tokohnya."],
        ["Harga pilihannya hilang.", 1, "Jalan tengah membebaskan tokoh dari keputusan yang seharusnya mengungkap dirinya."],
        ["Durasinya terlalu pendek.", 0, "Masalahnya bukan panjang cerita."]] },
    ],
    latihan: [
      { k: "atau", tipe: "atau", l: "Sepuluh pilihan", d: "Isi dua sisinya, lalu hapus yang jawabannya terlalu jelas.", n: 10 },
      { k: "adegan", l: "Adegan pilihan terberat", d: "Tulis tepat saat tokohnya hampir mendapat keinginannya.", t: 300, r: 11 },
      { k: "pembaca", l: "Jawaban dua pembaca", d: "Tanyakan: kalau jadi dia, kamu pilih apa?", r: 3 },
    ],
    lulus: "Dua orang yang membaca pilihannya bisa memberi jawaban berbeda.",
  },
  {
    n: 5, j: "Tekanan yang naik",
    inti: "Jangan hanya memperbesar bahayanya. Ulangi <b>jenis pilihan yang sama</b> dengan harga yang makin sulit dibenarkan.",
    kasus: [
      ["Walter White, Breaking Bad", "Ia mulai membuat narkoba “demi keluarga”. Alasan itu masuk akal di awal, lalu makin kosong setiap ia punya kesempatan berhenti. Di akhir ia mengaku melakukannya untuk dirinya sendiri.", "Alasan yang sama diulang sampai berbunyi seperti kebohongan."],
    ],
    tangga: {
      q: "Naiki tangga Eren. Di anak tangga mana Anda berhenti mendukungnya?",
      a: [["Penculik", "Eren kecil membunuh penculik untuk menyelamatkan Mikasa."], ["Titan", "Ia bersumpah membasmi titan setelah ibunya dimakan."], ["Liberio", "Ia menyerang kota musuh. Warga sipil ikut mati."], ["Rumbling", "Ia menghancurkan sebagian besar dunia, termasuk anak yang pernah ia tolong."]],
      w: "Dorongan dasarnya mirip di setiap anak tangga: melawan yang merampas kebebasannya. Yang berubah adalah siapa yang membayar. Ini penyederhanaan; Eren juga pernah putus asa, dan motifnya di akhir bercampur.",
    },
    latihan: [
      { k: "t1", l: "Anak tangga 1: masih kita dukung", d: "Tindakan tokoh dan harganya.", r: 3 },
      { k: "t2", l: "Anak tangga 2: mulai tidak nyaman", d: "Jenis tindakan yang sama, harga lebih tinggi.", r: 3 },
      { k: "t3", l: "Anak tangga 3: bisa berhenti, tetapi menolak", d: "Sebutkan jalan keluarnya dan alasan ia menolak.", r: 4 },
      { k: "t4", l: "Anak tangga 4: rusak selamanya", d: "Apa yang tidak bisa dikembalikan?", r: 3 },
    ],
    lulus: "Ada jalan keluar yang nyata di anak tangga 3, dan alasan menolaknya berasal dari keyakinan kelirunya.",
  },
  {
    n: 6, j: "Bentuk perubahan",
    inti: "Berkembang tidak selalu berarti membaik. Buktinya adalah <b>pilihan berbeda di situasi yang mirip</b>, bukan pengakuan “aku sudah berubah”.",
    daftar: [["Naik", "Marlin dulu melarang semua hal; akhirnya membiarkan Nemo masuk ke jaring demi menolong ikan lain."], ["Jatuh", "Walter dulu membunuh dengan berat hati; kemudian makin ringan."], ["Penebusan", "Zuko meninggalkan pengakuan ayahnya dan meminta maaf kepada pamannya."], ["Tetap", "Luffy relatif tetap; orang di sekitarnya yang berubah."], ["Balik lagi", "Hampir berubah, lalu mengulang cacatnya. Pola kebanyakan video seri Anda."]],
    kasus: [
      ["Zuko, Avatar: The Last Airbender", "Di Ba Sing Se, Zuko hampir berubah, lalu memilih salah dan mengkhianati pamannya. Ia mendapat semua yang ia kejar: pulang, dihormati, diterima ayahnya. Ternyata ia tetap gelisah.", "Beri tokoh kesempatan gagal berubah. Kemunduran membuat perubahannya terasa diperjuangkan."],
    ],
    uji: [
      { q: "Mana bukti perubahan yang paling kuat untuk Jule?", o: [
        ["Jule berkata, “Aing udah berubah.”", 0, "Ucapan murah. Tokoh bisa bilang apa saja."],
        ["Jule menangis dan menyesal.", 0, "Menyesal itu perasaan. Kita belum tahu apa yang akan ia lakukan."],
        ["Dulu ia menantang saat temannya mau pulang; sekarang ia membukakan pintu.", 1, "Situasinya mirip, tindakannya berbeda, dan ada harga: ia akan sendirian."]] },
    ],
    latihan: [
      { k: "jenis", tipe: "baris", l: "Jenis perubahan", d: "Naik, jatuh, penebusan, tetap, atau balik lagi." },
      { k: "awal", l: "Adegan awal", d: "Dilarang memakai kata berubah, sadar, menyesal, belajar.", t: 200, r: 9 },
      { k: "akhir", l: "Adegan kembar di akhir", d: "Situasinya mirip, pilihannya berbeda. Larangan katanya sama.", t: 200, r: 9 },
    ],
    lulus: "Pembaca bisa menyebut apa yang berubah hanya dengan membandingkan dua tindakan itu.",
  },
  {
    n: 7, j: "Hubungan dan cermin",
    inti: "Tokoh paling terlihat saat berhadapan dengan orang yang punya <b>luka mirip, tetapi jawaban berbeda</b>.",
    kasus: [
      ["Naruto dan Nagato", "Keduanya yatim, murid Jiraiya, dan kehilangan orang yang disayangi. Nagato ingin membuat dunia merasakan sakit; Naruto memilih tidak membalas.", "Pertarungannya adalah debat tentang cara menghentikan kebencian."],
      ["Eren dan Gabi", "Gabi membenci “iblis” Paradis seperti Eren membenci titan. Ia membunuh Sasha, lalu hidup di tengah keluarga Sasha dan mulai melihat mereka sebagai manusia.", "Berangkat dari kebencian serupa, lalu berpisah arah."],
      ["Lembar Anda: Jule dan Asep", "Jule takut ditinggalkan, Asep takut tidak diandalkan. Jule menahan orang dengan tantangan, Asep dengan bantuan.", "Cermin ini sudah Anda punya. Coba jadikan konflik utama."],
    ],
    uji: [
      { q: "Siapa cermin terbaik untuk Deyan, yang takut dirugikan?", o: [
        ["Orang yang jahat tanpa alasan.", 0, "Ia bisa jadi ancaman, tetapi tidak menguji keyakinan Deyan."],
        ["Orang yang juga pernah dirugikan, tetapi tetap memberi.", 1, "Luka sama, jawaban berbeda. Keberadaannya saja sudah membantah Deyan."],
        ["Orang yang sama pelitnya.", 0, "Ini kembaran. Lucu, tetapi tidak ada pertentangan gagasan."]] },
    ],
    latihan: [
      { k: "cermin", l: "Luka yang mirip, jawaban yang berbeda", d: "Tulis luka bersama, jawaban Jule, dan jawaban Asep.", r: 4 },
      { k: "adegan", l: "Jule dan Asep berebut menyelamatkan Abel", d: "Keduanya tampak peduli, tetapi masing-masing ingin menjadi orang yang dibutuhkan.", t: 300, r: 11 },
    ],
    lulus: "Tanpa nama pembicara pun pembaca tahu siapa yang bicara, dan keduanya sama-sama punya alasan masuk akal.",
  },
  {
    n: 8, j: "Adegan dan subteks",
    inti: "Satu adegan butuh: siapa ingin apa, apa yang menghalangi, dan apa yang berubah. Subteks adalah jarak antara yang <b>dikatakan</b> dan yang <b>dirasakan</b>.",
    banding: [["Diberi tahu", "Jule khawatir pada teman-temannya."], ["Ditunjukkan", "Jule mengetik “halah, palingan molor”, menghapusnya, lalu menelepon Asep untuk kesebelas kalinya."]],
    kasus: [
      ["Bau di Parasite", "Keluarga Park berkali-kali menyinggung bau Pak Kim dan keluarganya. Pak Kim hampir tidak membahas lukanya. Di puncak cerita, reaksi jijik Pak Park terhadap bau orang lain memicu Pak Kim menyerangnya.", "Satu detail kecil membawa seluruh penghinaan yang menumpuk."],
      ["Ramzi, Attack on Titan", "Eren menolong Ramzi, lalu menangis meminta maaf karena tahu apa yang akan ia lakukan.", "Dua tindakan yang bertabrakan menggantikan penjelasan panjang."],
    ],
    uji: [
      { q: "Abel marah pada Asep. Mana yang paling bersubteks?", o: [
        ["“Aku marah sama kamu, Sep.”", 0, "Jelas, tetapi penonton tidak perlu menebak apa pun."],
        ["Abel memotong gehunya jadi dua, memberikan separuh ke Jule, lalu menyimpan sisanya.", 1, "Asep dilewati tanpa sepatah kata. Gehu yang biasa jadi bahasa."],
        ["Narator: Abel sebenarnya kecewa.", 0, "Narator mengerjakan tugas adegannya."]] },
    ],
    latihan: [
      { k: "maaf", l: "Asep ingin minta maaf kepada Abel", d: "Ia tidak pernah mengucapkan maaf.", t: 250, r: 10 },
      { k: "bisu", l: "Adegan yang sama, tanpa dialog", d: "Tulis seperti rencana shot: apa yang terlihat kamera.", r: 8 },
      { k: "pembaca", l: "Yang dipahami pembaca", d: "Beri hanya versi tanpa dialog, lalu catat jawabannya.", r: 3 },
    ],
    lulus: "Versi tanpa dialog tetap dipahami orang yang belum membaca versi pertama.",
  },
  {
    n: 9, j: "Tanam, panen, twist",
    inti: "Petunjuk yang baik punya <b>fungsi lain</b> saat pertama muncul. Twist yang baik membuat adegan lama <b>lebih bermakna</b>, bukan membatalkannya.",
    kasus: [
      ["Naskah Anda: koper bocor", "Fungsi pertamanya membuat pembuka menegangkan. Fungsi keduanya menjelaskan kenapa pelaku tertangkap.", "Satu benda, dua pekerjaan."],
      ["Titan", "Awalnya titan adalah monster. Setelah terungkap bahwa titan dulunya manusia, kemenangan lama ikut terasa pahit.", "Kejadiannya tetap, artinya berubah."],
      ["Twist yang gagal", "Asep perlahan tergoda merusak barang, lalu penutupnya membuktikan ia sudah merusak sejak awal. Mengejutkan, tetapi perkembangannya terhapus.", "Pilih satu: kejatuhan atau pengungkapan."],
    ],
    uji: [
      { q: "Obeng Asep akan menyelamatkan Abel di akhir. Bagaimana menanamnya?", o: [
        ["Kamera menyorot obeng itu lama dengan musik tegang.", 0, "Penonton langsung tahu itu petunjuk."],
        ["Obengnya muncul pertama kali saat dibutuhkan.", 0, "Terasa seperti pertolongan jatuh dari langit."],
        ["Di awal, Asep mencari obeng yang terselip di telinganya sendiri.", 1, "Fungsi pertamanya lelucon, jadi penonton mengingatnya tanpa curiga."]] },
    ],
    latihan: [
      { k: "jawab", l: "Jawaban atau twist Anda", d: "Tentukan ini dulu.", r: 3 },
      { k: "p1", l: "Petunjuk pertama", d: "Fungsi pertamanya dan arti sebenarnya.", r: 3 },
      { k: "p2", l: "Petunjuk kedua", d: "Fungsi pertamanya dan arti sebenarnya.", r: 3 },
      { k: "p3", l: "Petunjuk ketiga", d: "Fungsi pertamanya dan arti sebenarnya.", r: 3 },
      { k: "uji", l: "Kapan pembaca mulai curiga?", d: "Lalu cek: twistnya memperdalam atau membatalkan adegan lama?", r: 3 },
    ],
    lulus: "Pembaca tidak menebak terlalu awal, tetapi setelah tahu, bisa menunjuk petunjuknya.",
  },
  {
    n: 10, j: "Tema sebagai pertanyaan",
    inti: "Pesan memberi jawaban: “jangan balas dendam”. Tema yang hidup memberi <b>pertanyaan</b> yang dijawab berbeda oleh tiap tokoh.",
    kasus: [
      ["Kebebasan, Attack on Titan", "Apakah kebebasan saya boleh merampas hidup orang lain? Eren, Armin, Reiner, dan Gabi menjawab berbeda lewat tindakan. Ayah Sasha ikut menjawab saat ia menolak membalas pembunuh anaknya.", "Tidak ada satu tokoh yang memegang seluruh jawaban."],
      ["Lembar Anda", "“Apakah orang masih butuh aku kalau aku tidak berguna?” Asep terus membantu, Jule terus menantang, Deyan terus menghitung, Abel tetap datang walau takut.", "Empat tokoh, satu pertanyaan, empat jawaban."],
    ],
    uji: [
      { q: "Mana yang berupa tema hidup?", o: [
        ["Persahabatan itu penting.", 0, "Semua orang setuju, jadi tidak ada yang bisa dipertentangkan."],
        ["Kalau memberi tanpa jaminan kembali, apakah kita selalu rugi?", 1, "Dua orang waras bisa menjawab berbeda, dan keduanya bisa diuji lewat tindakan."],
        ["Jangan pelit.", 0, "Ini nasihat. Cerita tinggal membuktikannya."]] },
    ],
    latihan: [
      { k: "tanya", tipe: "baris", l: "Pertanyaan tema", d: "Satu kalimat, diakhiri tanda tanya." },
      { k: "jawab", l: "Tiga jawaban lewat tindakan", d: "Tulis nama tokoh, jawabannya, dan satu tindakan yang menunjukkannya.", r: 6 },
      { k: "lawan", l: "Bela tokoh yang tidak Anda setujui", d: "Tulis argumen terkuatnya, sejujur mungkin.", r: 7 },
    ],
    lulus: "Tidak ada tokoh atau narator yang mengucapkan temanya.",
  },
  {
    n: 11, j: "Draf utuh",
    inti: "Gabungkan hasil minggu 3 sampai 10 menjadi cerita 1.500–2.500 kata. <b>Draf jelek yang selesai</b> lebih berguna daripada pembuka sempurna yang berhenti.",
    porsi: [[10, "Pembuka", "Masalah langsung terlihat; keyakinan keliru tampak berhasil."], [50, "Tangga", "Tiga pilihan, harganya makin tinggi."], [15, "Kemunduran", "Keinginan hampir didapat, tetapi ada yang rusak."], [15, "Pilihan akhir", "Pilihan termahal, tanpa jalan tengah."], [10, "Penutup", "Gambar dari pembuka kembali dengan arti baru."]],
    kasus: [],
    uji: [
      { q: "Di tengah draf, Anda sadar pembukanya jelek. Apa yang dilakukan?", o: [
        ["Balik dan perbaiki sampai bagus.", 0, "Inilah cara paling umum sebuah draf tidak pernah selesai."],
        ["Catat satu baris, lalu terus menulis.", 1, "Pembuka yang tepat sering baru ketahuan setelah ending selesai."],
        ["Mulai cerita baru.", 0, "Cerita baru juga akan jelek di tengah."]] },
    ],
    latihan: [
      { k: "satu", l: "Cerita dalam satu kalimat", d: "[Tokoh] ingin ___, tetapi ___, sehingga ia harus memilih ___ atau ___.", r: 3 },
      { k: "draf", l: "Draf cerita", d: "Jangan mengedit di tengah jalan.", t: 1500, r: 26 },
    ],
    lulus: "Drafnya punya akhir, dan tokohnya membuat pilihan mahal di sana.",
  },
  {
    n: 12, j: "Revisi dengan berpikir terbalik",
    inti: "Istirahatkan draf minimal <b>dua hari</b>, lalu cari cara merusaknya. Yang mudah dirusak berarti belum kuat.",
    daftar: [["Ganti tokohnya", "Kalau cerita tetap sama, tokohnya belum penting."], ["Balik pilihannya", "Kalau ending tetap sama, pilihannya palsu."], ["Hapus tiap adegan", "Kalau tidak ada yang rusak, buang."], ["Cari yang hilang selamanya", "Kalau tidak ada, taruhannya kosong."], ["Uji twist", "Memperdalam atau membatalkan adegan lama?"]],
    kasus: [],
    uji: [
      { q: "Dua dari tiga pembaca bosan di bagian yang sama. Apa yang dilakukan?", o: [
        ["Jelaskan maksud bagian itu kepada mereka.", 0, "Pembaca berikutnya tidak akan mendapat penjelasan Anda."],
        ["Perbaiki bagian itu.", 1, "Pembaca sering salah soal solusinya, tetapi jarang salah soal rasa bosannya."],
        ["Abaikan, itu selera.", 0, "Satu orang bisa selera. Dua orang di titik yang sama layak diperiksa."]] },
    ],
    latihan: [
      { k: "serang", l: "Hasil lima serangan", d: "Tulis apa yang rusak dari tiap serangan di atas.", r: 7 },
      { k: "kejam", l: "Ulasan paling kejam", d: "Tulis seolah Anda membenci cerita ini. Tandai satu kritik yang paling benar.", r: 6 },
      { k: "pembaca", l: "Tiga pembaca", d: "Di mana bosan? Di mana bingung? Menurutnya tokoh ingin apa?", r: 6 },
      { k: "draf2", l: "Draf kedua", d: "Salin draf minggu 11 ke sini, lalu perbaiki.", t: 1500, r: 26 },
      { k: "pendek", l: "Versi pendek untuk video", d: "Hanya pilihan akhir dan akibatnya. Tetap ikuti aturan channel.", r: 9 },
    ],
    lulus: "Nilai rubrik draf kedua minimal 16 dari 20.",
  },
];

const RUBRIK = [
  ["Keinginan tokoh konkret dan bisa difoto", 3],
  ["Keyakinan keliru terlihat dari tindakan", 3],
  ["Kejadian tersambung oleh sebab-akibat", 2],
  ["Tokoh ikut menyebabkan masalahnya", 2],
  ["Pilihan akhir berharga di kedua sisi", 4],
  ["Ada akibat yang tidak bisa dibatalkan", 5],
  ["Perubahan terbukti lewat tindakan", 6],
  ["Perasaan dan tema tidak dijelaskan langsung", 8],
  ["Petunjuk dan gambar awal terbayar", 9],
  ["Suara tiap tokoh bisa dibedakan", 7],
];

// Cerita yang dimainkan: p penonton, b baterai, g keadaan gambar
const CERITA = {
  a: { p: "1", b: 18, g: "", t: "Kamu Deyan. Kamu siaran dari sekolah kosong, dan penontonmu satu. Itu akun keduamu sendiri.", s: "Asep: “Yan, pinjem senter HP. Poek.”",
    o: [["Pinjamkan senternya", "x1"], ["“Baterainya buat siaran.”", "b"]] },
  x1: { p: "0", b: 9, g: "senter", buntu: 1, t: "Mereka masuk, mengambil tas yang ketinggalan, lalu pulang. Selesai.",
    s: "Deyan yang sudah mudah memberi tidak punya cerita. Keyakinan kelirunya harus menang dulu.", o: [["Kembali dan pilih lain", "a"]] },
  b: { p: "312", b: 11, g: "pintu", t: "Mereka masuk gelap-gelapan. Pintunya terbanting dan terkunci. Jeritan Abel masuk siaran, dan penontonmu naik jadi 312.", s: "Abel: “YAN! BUKA, YAN!”",
    o: [["Arahkan kamera ke pintu", "c"], ["Matikan siaran, bantu sekarang", "x2"]] },
  x2: { p: "0", b: 10, g: "senter", buntu: 1, t: "Kamu membuka pintunya dari luar. Mereka keluar. Besoknya semua orang lupa.",
    s: "Pilihannya benar, tetapi terlalu murah. Kamu baru melepas 312 penonton. Mimpinya harus hampir tercapai dulu.", o: [["Kembali dan naikkan harganya", "b"]] },
  c: { p: "2.940", b: 6, g: "pintu", d: "Hamba_99 mengirim Rp50.000: “buat suara yang paling kencang.”", t: "Donasi pertamamu malam ini. Di balik pintu, jeritan Abel berhenti di tengah kata.", s: "",
    o: [["Bacakan nama pendonasinya", "d1"], ["Panggil Abel", "d2"]] },
  d1: { p: "10.204", b: 1, g: "pintu", d: "Hamba_99 mengirim Rp100.000: “buat yang bawa obeng.”", t: "“Hatur nuhun, Hamba_99!” Donasi berikutnya langsung masuk, dan suara Asep ikut hilang. Sekarang kamu paham apa yang mereka beli.", s: "Jule, pelan: “Yan? You masih di situ?”", o: [["Lihat donasi terakhir", "e"]] },
  d2: { p: "10.204", b: 1, g: "pintu", d: "Hamba_99 mengirim Rp100.000: “buat yang bawa obeng.”", t: "“Bel?” Tidak ada jawaban. Donasi lain masuk, dan suara Asep ikut hilang. Sekarang kamu paham apa yang mereka beli.", s: "Jule, pelan: “Yan? You masih di situ?”", o: [["Lihat donasi terakhir", "e"]] },
  e: { p: "10.204", b: 1, g: "pintu", d: "Rp5.000.000 menunggu: “buat yang terakhir.”", t: "Penonton sepuluh ribu. Semua yang kamu kejar ada di layar ini. Baterai satu persen: cukup untuk siaran, atau untuk senter.", s: "",
    o: [["Terima donasinya", "f1"], ["Matikan siaran, nyalakan senter", "f2"]] },
  f1: { p: "10.204", b: 1, g: "mati", d: "Rp10.000.000 menunggu: “buat yang pegang HP.”", akhir: "Jatuh", t: "Jule berhenti memanggil. Lorongnya sunyi. Lalu sepuluh ribu penonton mengetik kalimat yang sama: “sekarang giliran kamu.”", s: "", o: [["Main lagi dari awal", "a"]] },
  f2: { p: "3", b: 100, g: "pagi", akhir: "Penebusan", t: "Senternya menyala tiga detik. Cukup untuk menemukan gagang pintu. Besoknya semua donasi lenyap. Kamu siaran lagi, tanpa akun keduamu.", s: "Penonton: 3.", o: [["Main lagi dari awal", "a"]] },
};
const BONGKAR = [
  ["Keyakinan yang menang dulu", "Pelit baterai justru membuat siarannya ramai.", 3],
  ["Tokoh ikut bersalah", "Mereka masuk dalam gelap karena senternya ditolak.", 2],
  ["Taruhan yang diketahui", "Deyan paham apa yang dibeli sebelum pilihan terakhir.", 1],
  ["Tanpa jalan tengah", "Satu persen hanya cukup untuk satu hal.", 4],
  ["Adegan kembar", "Senter yang sama diminta di awal dan dinyalakan di akhir.", 6],
  ["Gambar yang berubah arti", "Satu penonton palsu menjadi tiga penonton asli.", 9],
];
