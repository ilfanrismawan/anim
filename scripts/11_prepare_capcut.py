"""Prepare CapCut captions/audio locally; add final shot VIDs when encoding/upload finishes."""
from pathlib import Path
import json,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/11_final';EXPORT=B/'exports/11_final';EXPORT.mkdir(parents=True,exist_ok=True)
ROOT=Path('C:/Users/user/.codex/plugins/cache/CapCut/CapCut/0.2.7/skills/capcut-stdraft-builder');sys.path.insert(0,str(ROOT/'scripts'))
from apply_materials import apply_audio,apply_video,apply_transition
from apply_captions import apply_captions
state=json.loads((R/'capcut_state.json').read_text());original=json.loads((R/'capcut_caption_result.json').read_text());resource=original['resources'][0];words=[];corrections=[]
spelling={'innama':'innammaa','sududu':'syududu','Poe':'poé','teh':'téh','ETA':'éta','IE':'ieu','Kudu':'kudu','kepruk':'keprok'}
for utterance in resource['utterances']:
 for word in utterance['words']:
  if not word['text'].strip() or word['end_time']<=word['start_time']:continue
  adjusted=dict(word);adjusted['text']=spelling.get(word['text'],word['text'])
  if adjusted['text']!=word['text']:corrections.append({'original':word['text'],'display':adjusted['text'],'start_ms':word['start_time']})
  words.append(adjusted)
assert len(words)==119 and all(a['end_time']<=b['start_time'] for a,b in zip(words,words[1:]))
caption_resource={'vid':resource['vid'],'utterances':[{'start_time':w['start_time'],'end_time':w['end_time'],'text':w['text'],'words':[w]} for w in words]};(R/'word_caption_resources.json').write_text(json.dumps([caption_resource],ensure_ascii=False,indent=2),encoding='utf-8');(R/'caption_spelling_edits.json').write_text(json.dumps({'user_confirmed':{'innama sududu':'innammaa syududu','saria':'saria'},'display_normalization':corrections,'timestamps_changed':False},ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(ms):return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
(EXPORT/'iphone_word_by_word.srt').write_text('\n\n'.join(f"{i}\n{stamp(w['start_time'])} --> {stamp(w['end_time'])}\n{w['text']}" for i,w in enumerate(words,1))+'\n',encoding='utf-8')
draft={'version':'0.1.0','segments':[{'id':'draft','type':'DRAFT','attributes':{'width':1080,'height':1920,'ratio_type':'9:16'}}]};result=apply_audio(draft,meta_type='SOUND',source='vid://'+resource['vid'],start_ms=0,duration_ms=53708,volume=.9,layer=0);draft=result['draft'];voice_id=result['added_segment_ids'][0]
result=apply_captions(draft,[caption_resource],bindings={resource['vid']:[voice_id]},text_style={'font':'vimo://7314592902414340609','font_size':7.2,'alignment':1,'text_color':'#FFFFFFFF','border_color':'#000000FF','border_width':.04,'border_alpha':1.},layout={'position_x':0,'position_y':-.66,'scale_x':1,'scale_y':1,'layer':1});draft=result['draft'];caption_ids=result['added_segment_ids'];assert len(caption_ids)==119
story=json.loads((B/'reports/09_storyboard_timing.json').read_text())['shots'];sfx=[]
for shot in story[1:]:
 cut=round((shot['start']-1)*1000/30);result=apply_audio(draft,meta_type='SOUND',source=state['material_choices']['whoosh']['uri'],start_ms=max(0,cut-130),duration_ms=420,volume=.08);draft=result['draft'];sfx.extend(result['added_segment_ids'])
for frame,key,duration in [(1229,'tap',250),(1260,'popup',420)]:
 result=apply_audio(draft,meta_type='SOUND',source=state['material_choices'][key]['uri'],start_ms=round((frame-1)*1000/30),duration_ms=duration,volume=.08);draft=result['draft'];sfx.extend(result['added_segment_ids'])
(R/'capcut_audio_caption_seed.json').write_text(json.dumps(draft,ensure_ascii=False,indent=2),encoding='utf-8');state.update({'voice_segment_id':voice_id,'caption_segment_ids':caption_ids,'sfx_segment_ids':sfx,'caption_font':{'uri':'vimo://7314592902414340609','name':'Montserrat-Black'},'pending_word_spelling':[],'subtitle_style':'One word per source-timed caption, bottom safe area, white bold with black outline, no permanent panel.'});(R/'capcut_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'prepared_words':len(caption_ids),'sound_effects':len(sfx),'local_validation':result['check_result']['valid'],'cloud_saved':False}))
# Final footage is added only after actual VIDs exist; never fabricate media IDs.
media=R/'uploaded_final_shots.json'
if media.exists():
 items=json.loads(media.read_text());assert len(items)==7;ids=[]
 for shot,item in zip(story,items):
  assert item['shot']==shot['index'] and item['vid'];start=(shot['start']-1)*1000//30;end=shot['end']*1000//30;result=apply_video(draft,source='vid://'+item['vid'],start_ms=start,duration_ms=end-start,source_start_ms=0,volume=0.,layer=0);draft=result['draft'];ids.append(result['added_segment_ids'][0])
 for index in [0,1,5]:
  result=apply_transition(draft,source=state['material_choices']['transition']['uri'],from_segment_id=ids[index],to_segment_id=ids[index+1],duration_ms=133);draft=result['draft']
 (R/'capcut_ready_draft.json').write_text(json.dumps(draft,ensure_ascii=False,indent=2),encoding='utf-8');state['video_segment_ids']=ids;(R/'capcut_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print('CAPCUT_LOCAL_DRAFT_READY',len(draft['segments']))
