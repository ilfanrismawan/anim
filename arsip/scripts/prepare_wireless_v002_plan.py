from pathlib import Path
import json,csv
P=Path('D:/Anim/arsip/productions/wireless_story_v002');P.mkdir(exist_ok=True)
spec=[
(0,'Port iPhone kosong','ipon ieu teu dicolok kabel.','Macro port Lightning kosong; ponsel sudah berada di pad.','PHONE', 'desk'),
(1.82,'Reveal pasangan ponsel dan pad','Innamma Syududu!!','Cut ke setup pada meja; kabel hanya menuju pad.','PHONE PAD','desk'),
(3.8,'Respons pengisian di layar','Tapi batrena terisi.','Ikon baterai dari aset UI tampil pada permukaan layar ponsel, bukan kartu overlay.','PHONE PAD','desk'),
(5.68,'Pertanyaan: jalur energi','Listrikna masuk lewat mana? Innamaqolli Innama Qolla.','Kamera mengitari tepi ponsel lalu turun menuju batas pad; aksi berubah sepanjang beat ad-lib.','PHONE PAD','desk'),
(9.82,'Charger terhubung sumber listrik','Charger-nya tetap terhubung ka listrik.','Close-up konektor pad terpasang pada adaptor generik di stopkontak; bukan ujung USB bebas.','PAD POWER_SOURCE','desk'),
(12.3,'Batas sambungan tanpa kabel','Sambungan tanpa kabel cuma ada antara charger dan iPhone.','Side view interface pad–ponsel: port ponsel kosong, kabel berhenti di pad.','PAD PHONE','desk'),
(16.2,'Housing terbuka, TX terlihat','Di dalam charger ada kumparan.','Lid diangkat secara exploded illustration untuk mengungkap kumparan TX.','PAD TX','technical'),
(18.26,'Arus berbalik di kumparan TX','Rangkaian elektronik mengalirkan arus bolak-balik,','Macro top-down kawat dengan panah yang berganti arah, tanpa medan dulu.','TX','technical'),
(21.08,'Medan berubah terbentuk','menghasilkan medan magnet yang terus berubah.','Loop tertutup muncul dan pulsa arah berubah mengikuti fase AC.','TX FIELD','technical'),
(23.6,'Medan menjangkau RX','Medan ieu menjangkau kumparan penerima','Side reveal RX di bawah bodi; medan menghubungkan ruang, bukan partikel elektron.','TX RX FIELD','technical'),
(25.94,'Tegangan pada kumparan penerima','di balik bodi ipon, lalu menimbulkan tegangan.','Close-up sisi tembaga RX dari bawah; panah AC penerima baru aktif setelah medan terlihat.','RX','technical'),
(28.68,'Dua kumparan tidak menyentuh','Kedua kumparannya bahkan nggak saling bersentuhan.','Camera side profile menahan celah TX–RX; dua komponen sama-sama tajam.','TX RX','technical'),
(31.82,'Penyearah: AC menjadi DC','Penye-arah mengubah listrik bolak-balik tadi menjadi arus searah.','Macro blok penyearah; jalur/waveform AC di kiri, DC aktif sesudah perubahan.','POWER','technical'),
(35.5,'Rangkaian pengisian mengatur daya','Lalu, rangkaian pengisian mengatur daya','Fokus berpindah ke blok pengatur; alur keluaran terkendali, tanpa angka daya palsu.','POWER','technical'),
(37.68,'DC masuk melalui konektor baterai','yang masuk ke baterai.','Kamera mengikuti kabel DC sampai kontak emas baterai, bukan menembus sisi pouch.','POWER BATTERY','technical'),
(39.4,'Energi menjadi simpanan kimia','Listrikna kemudian disimpan secara kimia.','Exterior baterai beralih ke diagram dua elektroda; ikon Li+ berpindah ke elektroda negatif selama charging.','BATTERY CHEMICAL_DIAGRAM','technical'),
(42.18,'Tidak ada elektron melompat di celah','Jadi, bukan elektron yang melompat dari charger,','Kembali ke celah pad–ponsel, hanya loop medan di ruang udara; tidak ada electron beam.','TX RX FIELD','technical'),
(45.26,'Jalur penerima menuju baterai tetap berkabel','menyeberang celah, langsung masuk ke baterai.','Tunjukkan RX–rangkaian–kontak baterai sebagai jalur konduktor yang terpisah dari celah.','RX POWER BATTERY','technical'),
(47.66,'MagSafe memperbaiki alignment','Magnet MagSafe membantu kedua kumparan tetap sejajar.','Top-down sebelum/sesudah: offset menyusut sampai sumbu kumparan cocok.','TX RX MAGNET','technical'),
(51.16,'Posisi dijaga; sumber tetap charger','Tugasnya menjaga posisi. Listrik pengisiannya tetap berasal dari listrik charger.','Tahan ring sejajar lalu kamera mengikuti ke TX/kabel pada 52,96 s; magnet tidak memancarkan energi.','MAGNET TX PAD','technical'),
(55.88,'Sebagian energi menjadi panas','Sebagian energi berubah menjadi panas.','Macro zona amber kecil di sekitar coil; bukan api atau pembacaan suhu.','TX RX HEAT','technical'),
(58.74,'Offset mengganggu transfer','Posisi yang kurang pas juga bisa mengganggu transfer.','Perbandingan bergerak sumbu sejajar→bergeser; indikator transfer ilustratif meredup.','TX RX FIELD','technical'),
(61.56,'Kabel berhenti di pad','Kabel berhenti di charger.','Follow kabel dari konektor yang terpasang sampai masuk pad; ponsel tetap tanpa colokan.','PAD POWER_SOURCE','desk'),
(63.36,'Kesimpulan kembali ke penggunaan nyata','Medan magnet meneruskan transfer energinya. KEPROK ATUHH!!','Medan dan dua coil terlihat singkat, housing kembali tertutup lalu hero di meja untuk ad-lib akhir.','PAD PHONE TX RX FIELD','desk')]
starts=[round(r[0]*30)+1 for r in spec]+[2021];shots=[]
for i,(t,title,vo,action,focus,env) in enumerate(spec):
    a,b=starts[i],starts[i+1]-1
    shots.append({'id':f'S{i+1:02d}','start_frame':a,'end_frame':b,'start_seconds':(a-1)/30,'end_seconds':b/30,'duration_seconds':(b-a+1)/30,'title':title,'narration':vo,'visual_action':action,'focus_subjects':focus.split(),'environment':env,'samples':32,'samples_64_condition':'Only if final-resolution motion test shows unresolved shimmer/noise.','background_separation':'Keep relevant mechanism sharp; blur environment selectively. Literal f/1.4 may be used only where the required subject remains readable.','qa':'VO phrase must name the visible action/object; no fake measurements; no model recreation.'})
assert len(shots)==24 and sum(s['end_frame']-s['start_frame']+1 for s in shots)==2020
data={'revision':'v002 — mechanism-first 24 shots','fps':30,'total_frames':2020,'audio_duration_seconds':67.31755102040816,'vo_unchanged':True,'source_assets_reused':True,'old_blends_and_CapCut_draft_preserved':True,'shots':shots,'final_settings':{'engine':'EEVEE','resolution':[1080,1920],'samples_default':32,'samples_exception':64,'ray_tracing':False,'output':'PNG sequence','rendering':'per-shot, resumable with output integrity checks','encoding':'FFmpeg','editing':'CapCut Pro'},'new_visual_adapters':['Generic connected USB power-source context, no Apple design claim','Generic electrochemical diagram; not iPhone CAD','Existing battery icon positioned on the phone screen, no large HUD overlays']}
(P/'shot_plan_v002.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
with (P/'Shot_List_v002.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['id','start_frame','end_frame','start_seconds','end_seconds','title','narration','visual_action','environment']);w.writeheader();w.writerows({k:s[k] for k in w.fieldnames} for s in shots)
md='# Storyboard revisi v002 — 24 shot\n\nVO asli tetap 67,318 detik, timeline 2020 frame/30 fps. Setiap shot menunjukkan aksi sebab–akibat baru, bukan sekadar sudut kamera lain. File lama dan draft CapCut sebelumnya dipertahankan.\n\n'
for s in shots:md+=f"## {s['id']} · {s['start_seconds']:.2f}–{s['end_seconds']:.2f} s · {s['title']}\n\n**VO:** {s['narration']}\n\n**Visual:** {s['visual_action']}\n\n**Fokus:** {', '.join(s['focus_subjects'])}; background {s['environment']} dibuat blur tanpa menutupi mekanisme.\n\n"
md+='## Gate produksi\n\nBlocking still setiap shot → tes gerak mekanisme/fokus → preview lengkap resolusi rendah → QA narasi/visual → PNG final per shot setelah revisi preview dinyatakan layak. Jumlah shot bertambah, durasi dan jumlah frame film tetap.\n'
(P/'STORYBOARD_v002.md').write_text(md,encoding='utf8')
(P/'chemical_evidence.json').write_text(json.dumps({'scope':'Generic lithium-ion charging, not proprietary iPhone electrode construction','sources':[{'url':'https://www.energy.gov/science/doe-explainsbatteries','inspected':True,'claim':'Electrical input is stored as chemical potential; electrons use external circuit, ions move inside electrolyte.'},{'url':'https://ul.org/research-updates/what-are-lithium-ion-batteries/','inspected':True,'claim':'During charging lithium ions are released by the cathode and received by the anode.'}],'visual_metaphors':['Colored electrode plates','Li+ markers','Brightness indicates stored chemical energy qualitatively, without a fake numerical SOC']},indent=2),encoding='utf8')
print('STORYBOARD_READY',len(shots),'shots')
