"""Create Phase 1 storyboard and frame plan from the user's unchanged VO text."""
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
FPS = 60
RESOLUTION = [1080, 1920]
VO_LINES = [
    "Kalau maneh kehudangin pas lagi sare terus jadi mie ayam, tenang... Jangan galau, jangan risau.",
    "Minta ajah tanda tangan ke tihang listrik.",
    "Di situ aya sundel bawa helm bogo, INNAMAA SYUDUDUU!!",
    "tapi risoles isi vario 160cc itu ternyata bubur lemu milik Pak Wowo.",
    "Tah, Pak Wowo marah, terus berubah jadi speaker masjid. Padahal hari ieu Hari pahlawan nasional.",
    "Al-'ilmu quwwatun!",
    "Makanya tong sekali-kali nyimpen KTP di dalam Ramen Matcha yang lagi haneut.",
    "Nanti Kipas Anginnyah scroll Tiktok, terus daftar pns jadi streamer jomok.",
    "Padahal alumni grup WA keluarga udah nyaho inih dariti baheula.",
    "Makanya mereka bersihin WC pake guling ngambek.",
    "Jadi kesimpulannya, kalau maneh lagi ada badai cicilan, maneh harus pake kipas masuk angin.",
    "Sampai ketemu tahun depan kamari!",
]

SHOTS = [
    {"duration":6.8,"beat":"hook / berubah jadi mie ayam","narration":0,"subject":"Maneh terbangun dengan rambut mie dan mangkuk mie ayam di badan","new":"Frame pertama langsung menunjukkan perubahan tubuh yang absurd; dunia masih kamar malam","assets":["CHR_MieAyam_Transformed","SET_bedroom (re-use candidate: ketindihan/assets/SET_bedroom.blend)"],"size":"medium close-up","angle":"low three-quarter close-up","move":"fast dolly-push then settle","focal":"MIE_AYAM_Root / wajah","angle_reason":"Dekat dan rendah agar perubahan langsung terbaca di layar vertikal","move_reason":"Dorongan cepat menjadi kejadian pada frame pertama, lalu tenang mengikuti kata 'tenang'","start":"Maneh setengah bangun; mie terangkat dari kepala","end":"Maneh duduk, mangkuk mie tampak jelas","transition":"match-cut ke kertas tanda tangan yang berkibar di tepi frame","anchor":"kasur dan kepala tokoh tetap di tengah safe area","animation":"Rambut mie bergoyang; tokoh terbangun dan melihat mangkuk di badan","hook":""},
    {"duration":4.6,"beat":"aturan mimpi / tanda tangan","narration":1,"subject":"Kertas tanda tangan pada tiang lampu jalan","new":"Tiang listrik mendadak menjadi loket tanda tangan dalam dunia mimpi","assets":["PROP_Tiang_TTD_BuburLemu"],"size":"medium","angle":"worm's-eye side profile","move":"short crane-down to paper","focal":"SIGN_Paper dan tiang","angle_reason":"Sudut bawah membuat tiang terasa menjulang dan kertas tampak jadi pusat gag","move_reason":"Gerak turun mengikuti pena menuju garis tanda tangan","start":"Kertas kosong menempel di tiang","end":"MieAyam menandatangani kertas dengan gerakan cepat","transition":"hard cut saat pena terangkat","anchor":"tiang tetap vertikal dan kertas menghadap kamera","animation":"Kertas bergoyang; tangan menorehkan garis abstrak tanpa tulisan terbaca","hook":"kertas tiba-tiba jatuh masuk frame"},
    {"duration":4.5,"beat":"reveal Sundel Bogo / beat reaksi","narration":2,"subject":"Sundel berhelm Bogo menunggu di sisi tiang","new":"Sosok yang menunggu ternyata Sundel berhelm biru; reaksi muncul satu kali","assets":["CHR_Sundel_Bogo_Helmet","PROP_Tiang_TTD_BuburLemu"],"size":"medium close-up","angle":"over-the-shoulder three-quarter","move":"lateral truck from helmet to face","focal":"BOGO_Dome lalu SUND_Head","angle_reason":"Helm terbaca lebih dulu sebelum ekspresi tokoh, tanpa jumpscare","move_reason":"Pergeseran kamera menjadi re-hook yang mengungkap siapa pembawa helm","start":"Helm mengintip dari balik tiang","end":"Sundel terlihat utuh dan diam; sisakan ruang beat INNAMAA","transition":"cut on the reaction into the risoles rolling through foreground","anchor":"tiang berada di sisi kanan frame; Sundel tidak terpotong","animation":"Sundel mengangkat helm sedikit; reaksi tokoh satu beat, tanpa flash atau lunge","hook":"INNAMAA SYUDUDUU!! sebagai satu-satunya beat reaksi"},
    {"duration":5.0,"beat":"risoles / salah identitas","narration":3,"subject":"Risoles-skuter berubah secara visual menjadi mangkuk bubur lemu","new":"Objek yang dikira risoles isi skuter ternyata terhubung dengan bubur milik Pak Wowo","assets":["PROP_Risoles_Vario_160_Hybrid","PROP_Tiang_TTD_BuburLemu"],"size":"close-up","angle":"low lateral profile","move":"tracking truck alongside wheels","focal":"VARIO_Wheel_L to RISOLES_Crust, then BUBUR_Lemu","angle_reason":"Profil samping memperjelas roda dan bentuk risoles dalam komposisi yang sama","move_reason":"Tracking menjaga roda/spoke terbaca, lalu berhenti pada mangkuk bubur sebagai reveal","start":"Roda skuter masuk dari kiri","end":"Crust terbuka seperti tutup mangkuk; bubur tampak di bawahnya","transition":"match-cut warna bubur ke wajah Pak Wowo","anchor":"permukaan meja warung sebagai garis horizon","animation":"Skuter meluncur pelan; kulit risoles terangkat seperti tutup, tanpa ledakan","hook":"reveal bubur muncul sekitar pertengahan shot"},
    {"duration":5.9,"beat":"Pak Wowo marah / speaker masjid","narration":4,"subject":"Pak Wowo bereaksi lalu siluetnya menyatu dengan kabinet speaker","new":"Pak Wowo menjadi speaker; latar bergeser ke pelataran dengan arsitektur sederhana","assets":["CHR_PakWowo_to_SpeakerMasjid"],"size":"medium","angle":"front three-quarter","move":"tilt-up with a gentle push","focal":"WOWO_Head to MOSQUE_Speaker_Cabinet","angle_reason":"Wajah dan kabinet tetap terlihat bersamaan agar transformasi mudah dipahami","move_reason":"Tilt mengikuti perubahan tokoh yang naik menjadi bentuk speaker","start":"Pak Wowo menunjuk mangkuk bubur, alis marah","end":"Speaker berdiri pada posisi bahu Pak Wowo; kain merah-putih bergerak di latar","transition":"cut to speaker cone at the moment it vibrates","anchor":"pilaster dan lantai pelataran menjaga orientasi ruang","animation":"Badan Pak Wowo menguncup menjadi kabinet; tanpa potongan tubuh atau efek seram","hook":"kabinet speaker jadi siluet baru"},
    {"duration":4.2,"beat":"seruan Arab dari speaker","narration":5,"subject":"Cone speaker masjid bergetar lembut","new":"Kalimat Arab terdengar dari speaker; lingkar suara menjadi jembatan ke uap ramen","assets":["CHR_PakWowo_to_SpeakerMasjid"],"size":"extreme close-up","angle":"front-on macro","move":"short push-in then hold","focal":"MOSQUE_Speaker_Cone_1","angle_reason":"Cone memenuhi frame sehingga sumber suara jelas","move_reason":"Push-in singkat memberi ruang jeda pada kalimat Arab","start":"Cone diam","end":"Tiga riak suara melengkung menjauh ke kanan","transition":"match-cut riak suara ke uap di atas ramen","anchor":"bibir cone tetap menghadap kamera","animation":"Speaker cone bergerak kecil dan riak suara lembut, tanpa teks Arab baked-in","hook":"riak suara menghubungkan dua benda yang tidak seharusnya bertemu"},
    {"duration":4.0,"beat":"KTP ditemukan di dalam ramen","narration":6,"narration_override":"Makanya tong sekali-kali nyimpen KTP","subject":"Kartu identitas generik tersembunyi di antara mi","new":"Satu sisi kartu terangkat dari bawah mi; kartu tidak menampilkan data pribadi","assets":["PROP_Ramen_Matcha_KTP"],"size":"extreme close-up","angle":"top-down diagonal macro","move":"slow rack-focus push","focal":"KTP_Card corner","angle_reason":"Macro menunjukkan kartu muncul tanpa menampilkan nama atau nomor","move_reason":"Push pelan membuat reveal kecil terasa jelas di layar ponsel","start":"Permukaan mi bergelombang","end":"Sudut kartu muncul dari bawah mi","transition":"cut on the card edge to the full bowl","anchor":"garis bibir mangkuk tetap jadi batas komposisi","animation":"Mi bergeser sedikit membuka kartu generik","hook":"sudut kartu menyembul dari ramen"},
    {"duration":4.0,"beat":"ramen matcha masih hangat","narration":6,"narration_override":"di dalam Ramen Matcha yang lagi haneut.","subject":"Mangkuk ramen matcha, kartu, dan uapnya","new":"Reveal penuh memperlihatkan kartu berada di mangkuk yang mengepul","assets":["PROP_Ramen_Matcha_KTP","rice-cooker-matang/assets/kitchen_set.blend (reuse candidate; inspect before integration)"],"size":"close-up","angle":"high three-quarter","move":"short crane-up to reveal","focal":"RAMEN_Bowl and RAMEN_Steam_1","angle_reason":"Sudut tinggi menunjukkan kartu berada di dalam ramen, bukan di samping mangkuk","move_reason":"Crane-up mengubah macro menjadi komposisi makanan yang terbaca","start":"Kartu memenuhi sebagian frame","end":"Seluruh mangkuk dan uap terlihat","transition":"whip-pan mengikuti mi yang tertarik ke arah kipas","anchor":"meja warung berubin sebagai konteks; kartu tetap generic","animation":"Tiga jalur uap bergerak pelan; mangkuk tetap stabil","hook":"uap membentuk riak yang mengarah keluar frame"},
    {"duration":5.5,"beat":"kipas scroll / streamer PNS","narration":7,"subject":"Kipas menunjuk ponsel lalu match-cut ke streamer dengan ring light","new":"Kipas dan ponsel menjadi penghubung ke karakter streamer ber-ID card generik","assets":["PROP_Kipas_Scroll_Phone","CHR_PNS_StreamCreator"],"size":"medium","angle":"over-shoulder to front three-quarter","move":"whip-pan controlled then short dolly-in","focal":"PHONE_Screen to STREAM_Phone","angle_reason":"Ponsel dan kipas terlihat dulu, lalu ring light membuka konteks streamer","move_reason":"Whip-pan menjadi perpindahan energi, dolly-in berhenti saat wajah streamer terlihat","start":"Kipas berputar di samping ponsel berisi feed tile abstrak","end":"Streamer duduk rapi di depan ring light dan mikrofon","transition":"screen match-cut to generic family-chat bubbles","anchor":"meja kos tetap horizontal; ponsel tidak terbalik","animation":"Feed tile bergeser tanpa logo; kipas berhenti berputar saat ring light menyala","hook":"ring light tampak seperti kipas kedua"},
    {"duration":4.6,"beat":"grup WA keluarga tahu duluan","narration":8,"subject":"Ponsel dengan gelembung chat generik dan siluet keluarga di kedalaman","new":"Alumni grup keluarga terasa mengetahui lelucon sebelum tokoh utama","assets":["PROP_Kipas_Scroll_Phone (reuse phone body/screen); no family character asset yet"],"size":"phone close-up to medium","angle":"phone POV then over-shoulder","move":"dolly-out reveal","focal":"PHONE_Screen generic chat tiles","angle_reason":"Mulai dari layar lalu mundur untuk memperlihatkan tokoh menatap ponsel","move_reason":"Pullback mengungkap reaksi tokoh dan bayangan siluet keluarga di belakang","start":"Dua gelembung chat abstrak muncul pada layar","end":"Tokoh mengangguk kesal; siluet keluarga tampak sebagai refleksi, bukan karakter baru","transition":"cut on the nod to the bathroom gag","anchor":"ponsel tegak, UI generik tanpa nama/kontak atau merek","animation":"Gelembung naik satu per satu; tidak ada teks ajakan atau pesan personal","hook":"chat terbaru muncul sebelum tokoh sempat membuka ponsel"},
    {"duration":4.6,"beat":"guling membersihkan WC","narration":9,"subject":"Guling ngambek mengusap dudukan WC","new":"Guling marah justru melakukan pekerjaan bersih-bersih dengan gerak hati-hati","assets":["PROP_Bolster_Ngambek_WC"],"size":"medium close-up","angle":"floor-level side view","move":"short tracking move","focal":"BOLSTER_Body then WC_Seat","angle_reason":"Sudut rendah memperjelas WC, guling, dan sikat sebagai aksi komedi","move_reason":"Tracking pendek mengikuti ujung guling tanpa mempercepat gerak","start":"Guling menatap WC dengan alis miring","end":"Guling menyeka dudukan; sikat tetap terlihat di samping","transition":"match-cut lingkar dudukan ke ring kipas","anchor":"ubin kamar mandi dan tank WC tegak lurus frame","animation":"Guling menekan dan mengusap sekali; tidak ada kotoran eksplisit","hook":"ekspresi ngambek bertahan sambil guling bekerja"},
    {"duration":5.7,"beat":"badai cicilan / kipas masuk angin","narration":10,"subject":"Kipas berputar di tengah pusaran koin; tokoh menahan perut","new":"Badai cicilan divisualkan sebagai koin yang berputar; tokoh membawa kipas ke perut","assets":["PROP_Cicilan_Storm_Fan","CHR_MieAyam_Transformed"],"size":"wide to medium","angle":"high three-quarter","move":"short orbit with a controlled push","focal":"CICILAN_Coin_1 to FAN_Rotor","angle_reason":"Sudut tinggi memperlihatkan pola pusaran tanpa membuat ruang kehilangan orientasi","move_reason":"Orbit parsial mengungkap kipas sebagai pusat badai, lalu push ke tokoh","start":"Koin bergerak mengitari kipas pelan","end":"Tokoh memegang perut; kipas diarahkan ke badan","transition":"dolly-in to face for the final loop","anchor":"lantai/ubin tetap terlihat dan arah pusaran konsisten","animation":"Koin beredar tanpa menabrak kamera; aliran angin menggerakkan kain tokoh","hook":"koin membentuk pusaran melingkar di sekitar rotor"},
    {"duration":4.3,"beat":"ending / loop ke hook","narration":11,"subject":"Tokoh kembali terbangun di ranjang; jam berputar mundur","new":"Kalimat penutup menutup putaran mimpi dan menyambung ke frame mie ayam pembuka","assets":["CHR_MieAyam_Transformed","SET_bedroom (re-use candidate: ketindihan/assets/SET_bedroom.blend)"],"size":"profile close-up","angle":"same low three-quarter as S01","move":"ease-out then locked match frame","focal":"MIE_AYAM_Root / wajah","angle_reason":"Komposisi mengulang shot pertama agar loop visual terbaca tanpa teks tambahan","move_reason":"Kamera melambat ke pose S01 dan menahan satu beat setelah kata terakhir","start":"Jam kecil berputar mundur di latar","end":"Mie bergoyang pada posisi dan skala yang sama dengan frame pertama","transition":"match frame S01 for a seamless loop","anchor":"posisi mata, rambut mie, arah key light, dan crop identik dengan S01","animation":"Tokoh menutup mata; jam berbalik; rambut mie bergerak seperti awal","hook":"loop berakhir pada pose yang memulai video"},
]

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def main():
    for folder in ("scenes", "renders/frames", "previews", "camera_briefs", "reports"):
        (PROJECT/folder).mkdir(parents=True, exist_ok=True)
    source = "# VO sumber (diberikan pengguna)\n\nTeks dipertahankan apa adanya untuk perencanaan visual. Belum ada file audio, jadi timing storyboard belum dikunci ke rekaman.\n\n" + "\n\n".join(VO_LINES) + "\n"
    write(PROJECT/"source_vo.md", source)
    brief = {
        "topic":"Mimpi absurd: kebangun jadi mie ayam",
        "niche":"surreal comedy / clay-stylized 3D short",
        "audience":"Gen Z & Gen Alpha, 12–25; VO asli mempertahankan campuran Indonesia-Sunda pengguna",
        "language":"id-ID with user-supplied Indonesian-Sunda VO; subtitles later in full everyday Indonesian except Arabic/INNAMAA beat",
        "narrative_question":"Sejauh mana dunia mimpi ini berubah sebelum tokohnya kembali ke awal?",
        "duration_seconds":round(sum(s["duration"] for s in SHOTS),2),"fps":FPS,"resolution":RESOLUTION,"visual_style":"Clay/stylized 3D comedy, soft tactile materials, readable silhouettes, no gore or jumpscare",
        "render_engine":"Eevee ONLY","editorial_assembly":"CapCut Pro ONLY",
        "shot_delivery":"Independent shots; render, inspect, encode, hand off one shot at a time",
        "voiceover_source":"source_vo.md (text supplied by user; audio not yet supplied)",
        "scientific_claims_to_verify":[],
        "story_status":"visual adaptation of supplied surreal VO; not an educational or factual explainer",
        "timing_status":"provisional estimate until actual recorded VO is aligned",
        
        "visual_reveals":["body transforms into mie ayam","Sundel with generic Bogo helmet","risoles/skuter reveal bubur lemu","Pak Wowo transforms into speaker","KTP steams inside ramen matcha","fan scrolls generic feed and match-cuts to streamer","family chat gag","angry bolster cleans WC","coin storm around fan","ending loops to bedroom opening"],
        "reuse_candidates_to_inspect_before_integration":["ketindihan/assets/SET_bedroom.blend","rice-cooker-matang/assets/kitchen_set.blend"],
        "production_constraints":["No baked hook/subtitle/labels in Blender","No brand logos or personal information on phones/cards","No CTA added","Use polished assets under assets/polished/","Check asset orientation and set dressing before scene build"]
    }
    write(PROJECT/"project_brief.json", json.dumps(brief,ensure_ascii=False,indent=2)+"\n")
    fps=FPS; frame=1; shots=[]
    for i,d in enumerate(SHOTS,1):
        count=round(d["duration"]*fps); start=frame; end=frame+count-1; frame=end+1
        shot={
            "id":f"S{i:02d}","segment":d["beat"],"start_frame":start,"end_frame":end,"duration_s":d["duration"],
            "beat":d["beat"],"narration":d.get("narration_override",VO_LINES[d["narration"]]),"subject":d["subject"],"new_information":d["new"],
            "assets":d["assets"],"shot_size":d["size"],"angle_family":d["angle"],"camera_move":d["move"],
            "camera_angle_reason":d["angle_reason"],"camera_movement_reason":d["move_reason"],
            "movement_start":d["start"],"movement_end":d["end"],"focal_target":d["focal"],
            "camera":"CAM_"+f"S{i:02d}","camera_rig":"virtual camera with verified look-at target and 9:16 safe margins",
            "lens_mm_or_ortho":35,"reveal_technique":"none","reveal_reason":"",
            "geometry_visibility_strategy":"normal opaque assets; no cross-section or hidden-geometry reveal",
            "scale_transition_strategy":"match scale only at editorial cuts; no camera-through-wall move",
            "orientation_anchor":d["anchor"],"animation":d["animation"],"transition_intent":d["transition"],
            "fact_status":"no factual claim; absurd visual metaphor from supplied VO",
            "technical_qa":"Eevee; 1080x1920; 60 fps; clean render without hook/subtitles/labels; safe vertical framing; no jumpscare/gore",
            "timing_status":"provisional; align to recorded VO before final frame ranges",
            "on_screen_hook_capcut":d.get("hook",""),"claims":[]
        }
        shots.append(shot)
    plan={"fps":fps,"total_frames":frame-1,"duration_s":round((frame-1)/fps,3),"status":"Phase 1 storyboard; timing provisional until VO recording/alignment","shots":shots}
    write(PROJECT/"shot_plan.json",json.dumps(plan,ensure_ascii=False,indent=2)+"\n")
    rows=["# Storyboard — Mimpi absurd: kebangun jadi mie ayam","",
          "Status: **blocking plan v1, 12 shot, 61.2 detik estimasi @ 60 fps.** Naskah disalin apa adanya dari `source_vo.md`; belum ada audio, jadi frame range final harus disesuaikan ke rekaman. Tidak ada klaim edukasi yang ditambahkan. Semua hook/subtitle dibuat di CapCut, bukan dibakar ke render Blender.","",
          "| Shot | Waktu | VO sumber | Visual reveal | Kamera / gerak | Aset |", "|---|---:|---|---|---|---|"]
    for s in shots:
        t0=(s["start_frame"]-1)/fps; t1=s["end_frame"]/fps
        cells=[s["id"],f"{t0:.1f}–{t1:.1f}s",s["narration"],s["new_information"],f"{s['shot_size']}; {s['angle_family']}; {s['camera_move']}",", ".join(s["assets"])]
        rows.append("| "+" | ".join(c.replace("|","/").replace("\n"," ") for c in cells)+" |")
    rows += ["","## Ritme dan kontinuitas","",
             "- Re-hook visual muncul pada perubahan tiap 4–7 detik: transformasi mie, kertas di tiang, Sundel berhelm, risoles-skuter, speaker, riak suara, ramen, fan/streamer, chat keluarga, guling-WC, pusaran koin, lalu loop.",
             "- Pembuka menampilkan kejadian sejak frame pertama. Tanpa teks hook.",
             "- Match-cut visual: riak suara speaker → uap ramen; ring dudukan WC → ring kipas; pose terakhir → komposisi awal S01.",
             "- `INNAMAA SYUDUDUU!!` dipakai sekali saja di S03. Tidak ada ajakan/CTA tambahan.",
             "- UI ponsel dan kartu identitas tetap generik tanpa logo, nama, atau data pribadi. UI dibuat diegetik di Blender; caption dan subtitle tetap editorial CapCut.",
             "- Suasana mimpi komedi, bukan horor grafis; tanpa gore dan tanpa jumpscare.","",
             "## Asset audit singkat","",
             "- Pakai file polished di `assets/polished/` untuk 10 aset lokal. Master sumber di `assets/` dipertahankan.",
             "- `ketindihan/assets/SET_bedroom.blend` dan `rice-cooker-matang/assets/kitchen_set.blend` tersedia sebagai kandidat reuse, tetapi isi/orientasi/attachment point harus diperiksa sebelum scene build.",
             "- Belum ada aset tokoh keluarga; S09 memakai UI chat generik dan refleksi siluet, tidak membuat karakter keluarga baru.","",
             "## Gate storyboard","",
             "Tahap berikutnya: blocking scene 9:16 per shot memakai aset polished. Timing di atas bersifat provisional sampai rekaman VO/alignment tersedia. Sebelum render final, kunci shot timing ke audio dan lakukan QA contact frames per shot.",""]
    write(PROJECT/"storyboard.md","\n".join(rows))
    print(f"Wrote storyboard: {len(shots)} shots / {frame-1} frames / {(frame-1)/fps:.1f}s")

if __name__=="__main__": main()
