from pathlib import Path
import json,sys
SK=Path('C:/Users/user/.codex/plugins/cache/CapCut/CapCut/0.2.7/skills/capcut-stdraft-builder')
sys.path.insert(0,str(SK/'scripts'))
from apply_materials import apply_video,apply_audio,apply_transition
from apply_captions import apply_captions
from _draft import load,finish
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v002')
recipe=json.loads((P/'edit_recipe.json').read_text())
media=json.loads((P/'uploaded_media.json').read_text());media={v['clientId']:v for v in media}
assert set(media)=={v['id'] for v in recipe['scenes']},'Final video uploads incomplete'
assert all(v['success'] and v['public_success'] and v['vid'] for v in media.values())
vo=next(v for v in json.loads(Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001/uploaded_media.json').read_text()) if v['clientId']=='media-10')
assert vo['success'] and vo['public_success']
draft={'version':'0.1.0','segments':[{'id':'70566374-7ccd-42a7-922d-2f36396eb4a2','type':'DRAFT','attributes':{'width':1080,'height':1920,'ratio_type':'custom'}}]}
audit=[];video_ids={}
def take(r,label):
    global draft
    assert r['check_result']['valid'],r['check_result'];draft=r['draft'];audit.append({'operation':label,'added':r['added_segment_ids'],'warnings':r['warnings']});return r
for s in recipe['scenes']:
    r=take(apply_video(draft,source='vid://'+media[s['id']]['vid'],start_ms=s['start_ms'],duration_ms=s['duration_ms'],source_start_ms=0,volume=0,layer=0),'final '+s['id']);video_ids[s['id']]=r['added_segment_ids'][0]
r=take(apply_audio(draft,meta_type='SOUND',source='vid://'+vo['vid'],start_ms=0,duration_ms=67318,source_start_ms=0,volume=recipe.get('voice_gain',1),layer=0),'original VO');audio=r['added_segment_ids'][0]
words=json.loads((P/'word_captions.json').read_text())
take(apply_captions(draft,[{'vid':vo['vid'],'utterances':words}],bindings={vo['vid']:[audio]},layout={'position_y':-.65,'scale_x':1,'scale_y':1,'position_x':0},text_style={'font':'vimo://7314592902414340609','font_size':14,'alignment':1,'text_color':'#FFFFFF','border_color':'#000000','border_width':.08,'border_alpha':1}),'141 approved script words')
for fx in recipe['sound_effects']:
    take(apply_audio(draft,meta_type='SOUND',source=fx['source'],start_ms=fx['start_ms'],duration_ms=fx['duration_ms'],source_start_ms=0,volume=fx['volume']),'SFX '+fx['label'])
for tr in recipe['transitions']:
    take(apply_transition(draft,source=tr['source'],from_segment_id=video_ids[tr['from']],to_segment_id=video_ids[tr['to']],duration_ms=tr['duration_ms']),'transition '+tr['from']+' to '+tr['to'])
segs=draft['segments'];videos=sorted((s for s in segs if s['type']=='VIDEO'),key=lambda s:s['timeline']['start.ms']);texts=sorted((s for s in segs if s['type']=='TEXT'),key=lambda s:s['timeline']['start.ms'])
assert len(videos)==24 and len(texts)==141
assert [s['attributes']['content'] for s in texts]==[w['text'] for w in words]
assert all(a['timeline']['start.ms']+a['timeline']['duration.ms']==b['timeline']['start.ms'] for a,b in zip(videos,videos[1:]))
assert videos[-1]['timeline']['start.ms']+videos[-1]['timeline']['duration.ms']==67333
assert sum('transition' in s['attributes'] for s in videos)==6
(P/'draft_atomic_output.json').write_text(json.dumps(draft,ensure_ascii=False,separators=(',',':')),encoding='utf8')
# Transport-only ID serialization, matching the API-compatible v001 import.
# All media, timing, style and effect application above uses the plugin's atomic functions.
ordered=sorted(segs,key=lambda s:({'DRAFT':0,'VIDEO':1,'AUDIO':2,'TEXT':3}.get(s['type'],4),s.get('timeline',{}).get('start.ms',0)))
counts={};mapping={}
for s in ordered:
    prefix={'DRAFT':'d','VIDEO':'v','AUDIO':'a','TEXT':'c'}.get(s['type'],'x');counts[prefix]=counts.get(prefix,0)+1;mapping[s['id']]=s['id'] if s['type']=='DRAFT' else prefix+'2'+str(counts[prefix]).zfill(3)
for s in ordered:
    s['id']=mapping[s['id']]
    if 'parent_id' in s:s['parent_id']=mapping[s['parent_id']]
    for k in ['scale_x','scale_y','position_x']:
        if s.get('layout',{}).get(k)==(0 if k=='position_x' else 1):s['layout'].pop(k)
draft['segments']=ordered;model,_,_=load(draft);checked=finish(model,draft,[],[],[],[]);assert checked['check_result']['valid']
(P/'draft_api.json').write_text(json.dumps(draft,ensure_ascii=False,separators=(',',':')),encoding='utf8')
(P/'id_serialization_map.json').write_text(json.dumps(mapping,indent=2))
(P/'local_edit_validation.json').write_text(json.dumps({'videos':24,'word_captions':141,'SFX':10,'transitions':6,'duration_ms':67333,'VO_reused':True,'API_ID_serialization_only':True,'authorized_full_replacement':True,'cloud_saved':False,'audit':audit},indent=2))
print('CAPCUT_V002_LOCAL_VALIDATION_PASSED',len(draft['segments']),'segments')
