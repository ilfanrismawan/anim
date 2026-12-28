from pathlib import Path
import json,re
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001');S=Path('D:/Anim/arsip/productions/wireless_story_v001');F=Path('D:/Anim/arsip/productions/wireless_final_v001')
raw=json.loads((P/'script_word_alignment_raw.json').read_text(encoding='utf8'))
asr=json.loads((S/'voice_alignment_asr.json').read_text(encoding='utf8'))['segments']
phrases=json.loads((F/'CapCut_Editing_Package/03_Subtitles/captions.json').read_text(encoding='utf8'))
words=[dict(w) for w in raw['words']];i=0
for phrase,anchor in zip(phrases,asr):
    n=len(phrase['text'].split());group=words[i:i+n]
    for w in group:w['start']=max(w['start'],anchor['start']);w['end']=min(w['end'],anchor['end'])
    group[0]['start']=anchor['start'];group[-1]['end']=anchor['end'];i+=n
assert i==len(words)
for a,b in zip(words,words[1:]):assert a['end']<=b['start'],(a,b)
assert all(w['end']>w['start'] for w in words)
script=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02/NASKAH_PENGGUNA.txt').read_text(encoding='utf8')
assert [w['text'] for w in words]==script.split()
def stamp(t):
    ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
(P/'Subtitle_Kata_Per_Kata.srt').write_text('\n'.join(f"{i}\n{stamp(w['start'])} --> {stamp(w['end'])}\n{w['text']}\n" for i,w in enumerate(words,1)),encoding='utf-8-sig')
utterances=[{'text':w['text'],'start_time':round(w['start']*1000),'end_time':round(w['end']*1000),'words':[{'text':w['text'],'start_time':round(w['start']*1000),'end_time':round(w['end']*1000)}]} for w in words]
(P/'word_captions.json').write_text(json.dumps(utterances,indent=2,ensure_ascii=False),encoding='utf8')
timeline=json.loads((S/'timeline.json').read_text(encoding='utf8'))
scenes=[]
for n,s in enumerate(timeline['shots'],1):
    start=round((s['start_frame']-1)*1000/30);end=round(s['end_frame']*1000/30)
    scenes.append({'id':s['id'],'client_id':'media-'+str(n),'start_ms':start,'duration_ms':end-start,'source_start_ms':0})
transitions=[{'from':scenes[k-1]['id'],'to':scenes[k]['id'],'boundary_ms':scenes[k]['start_ms'],'duration_ms':200,'source':'vimo://7317281163750412801','title':'模糊横移 / blurred horizontal wipe'} for k in [2,4,6,8]]
sounds=[{'label':'soft placement click','source':'sid://6817658823637993473','start_ms':2167,'duration_ms':1000,'volume':.06},{'label':'soft alignment click','source':'sid://6817658823637993473','start_ms':51733,'duration_ms':1000,'volume':.06}]
sounds += [{'label':'soft transition whoosh','source':'sid://6817674819585181698','start_ms':t['boundary_ms']-250,'duration_ms':1000,'volume':.045} for t in transitions]
recipe={'canvas':[1080,1920],'source_fps':30,'duration_ms':67333,'scenes':scenes,'voice_over':{'client_id':'media-10','start_ms':0,'duration_ms':67318,'volume':1},'caption_count':len(utterances),'caption_style':{'font':'vimo://7314592902414340609','font_size':8,'alignment':1,'text_color':'#FFFFFFFF','border_color':'#000000FF','border_width':.08,'border_alpha':1},'caption_layout':{'position_x':0,'position_y':-.65,'scale_x':1,'scale_y':1,'layer':1},'transitions':transitions,'sound_effects':sounds,'background_music':False}
(P/'edit_recipe.json').write_text(json.dumps(recipe,indent=2,ensure_ascii=False),encoding='utf8')
(P/'capcut_context.json').write_text(json.dumps({'session_id':'789dbe48-718b-4631-a82a-dc00fb4f1b1b','package_id':'','draft_created':False,'upload_status':'Not started: automatic approval review rejected upload; explicit user approval requested.','media_count':10},indent=2),encoding='utf8')
(P/'PERSIAPAN.md').write_text('''# Persiapan edit CapCut

- 141 cue subtitle: satu kata tampil pada satu waktu, teks persis naskah termasuk Sunda dan ad-lib.
- Timing berasal dari forced alignment naskah pada VO lokal, dengan batas kalimat dari ASR. Ini timing otomatis, bukan hasil pemeriksaan dengar manual.
- Font Montserrat Black, putih dengan outline hitam, posisi bawah-tengah.
- 6 SFX: 2 klik lembut dan 4 whoosh pelan.
- 4 transisi blur horizontal 200 ms pada perpindahan SC02→03, SC04→05, SC06→07 dan SC08→09.
- Durasi, kecepatan, model dan animasi sumber tetap dipertahankan; VO mulai nol.

Belum diterapkan atau disimpan sebagai draft CapCut. Pengunggahan 9 video dan 1 VO ditolak oleh persetujuan otomatis sebelum proses unggah dimulai. Izin unggah eksplisit pengguna diperlukan untuk melanjutkan; tidak ada media yang terunggah.
''',encoding='utf8')
print('LOCAL_WORD_EDIT_PREPARED',len(utterances),'captions',len(sounds),'SFX',len(transitions),'transitions')
