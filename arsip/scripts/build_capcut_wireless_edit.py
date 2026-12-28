from pathlib import Path
import json,sys
SK=Path('C:/Users/user/.codex/plugins/cache/CapCut/CapCut/0.2.7/skills/capcut-stdraft-builder')
sys.path.insert(0,str(SK/'scripts'))
from apply_materials import apply_video,apply_audio,apply_transition
from apply_captions import apply_captions
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001')
recipe=json.loads((P/'edit_recipe.json').read_text(encoding='utf8'));media=json.loads((P/'uploaded_media.json').read_text());byclient={r['clientId']:r for r in media}
assert all(r['success'] and r['public_success'] and r['vid'] for r in media)
draft={'version':'0.1.0','segments':[{'id':'draft','type':'DRAFT','attributes':{'width':1080,'height':1920,'ratio_type':'custom'}}]}
audit=[];video_ids={}
def take(result,label):
    global draft
    assert result['check_result']['valid'],result['check_result']
    draft=result['draft'];audit.append({'operation':label,'added':result['added_segment_ids'],'updated':result['updated_segment_ids'],'warnings':result['warnings']})
    return result
for s in recipe['scenes']:
    r=take(apply_video(draft,source='vid://'+byclient[s['client_id']]['vid'],start_ms=s['start_ms'],duration_ms=s['duration_ms'],source_start_ms=0,volume=0,layer=0),'add '+s['id'])
    video_ids[s['id']]=r['added_segment_ids'][0]
vo=recipe['voice_over'];vid=byclient[vo['client_id']]['vid']
r=take(apply_audio(draft,meta_type='SOUND',source='vid://'+vid,start_ms=0,duration_ms=vo['duration_ms'],source_start_ms=0,volume=1,layer=0),'add original VO')
audio_id=r['added_segment_ids'][0]
captions=json.loads((P/'word_captions.json').read_text(encoding='utf8'))
style=recipe['caption_style'].copy();style['text_color']='#FFFFFF';style['border_color']='#000000'
take(apply_captions(draft,[{'vid':vid,'utterances':captions}],bindings={vid:[audio_id]},layout=recipe['caption_layout'],text_style=style),'apply 141 script words')
for s in recipe['sound_effects']:
    take(apply_audio(draft,meta_type='SOUND',source=s['source'],start_ms=s['start_ms'],duration_ms=s['duration_ms'],volume=s['volume']),'SFX '+s['label'])
for t in recipe['transitions']:
    take(apply_transition(draft,source=t['source'],from_segment_id=video_ids[t['from']],to_segment_id=video_ids[t['to']],duration_ms=t['duration_ms']),'transition '+t['from']+' to '+t['to'])
segments=draft['segments'];videos=[s for s in segments if s['type']=='VIDEO'];texts=[s for s in segments if s['type']=='TEXT'];audios=[s for s in segments if s['type']=='AUDIO']
assert len(videos)==9 and len(texts)==141 and len(audios)==7
assert [s['attributes']['content'] for s in sorted(texts,key=lambda s:s['timeline']['start.ms'])]==[c['text'] for c in captions]
assert sum('transition' in s['attributes'] for s in videos)==4
ordered=sorted(videos,key=lambda s:s['timeline']['start.ms'])
assert all(a['timeline']['start.ms']+a['timeline']['duration.ms']==b['timeline']['start.ms'] for a,b in zip(ordered,ordered[1:]))
assert ordered[-1]['timeline']['start.ms']+ordered[-1]['timeline']['duration.ms']==67333
(P/'draft_to_push.json').write_text(json.dumps(draft,ensure_ascii=False,separators=(',',':')),encoding='utf8')
(P/'local_edit_validation.json').write_text(json.dumps({'video_segments':9,'caption_words':141,'audio_segments':7,'transitions':4,'duration_ms':67333,'source_media_ids':{k:v['vid'] for k,v in byclient.items()},'video_segment_ids':video_ids,'voice_segment_id':audio_id,'audit':audit,'cloud_saved':False},indent=2,ensure_ascii=False),encoding='utf8')
print('CAPCUT_LOCAL_EDIT_VALIDATED',len(segments),'segments',flush=True)
