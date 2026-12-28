from pathlib import Path
import json,shutil
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v002');P.mkdir(exist_ok=True)
shots=json.loads(Path('D:/Anim/arsip/productions/wireless_story_v002/shot_plan_v002.json').read_text())['shots']
scene=[]
for s in shots:
    start=round((s['start_frame']-1)/30*1000);end=round(s['end_frame']/30*1000)
    scene.append({'id':s['id'],'file':f"D:/Anim/arsip/productions/wireless_final_v002/scenes/{s['id']}.mp4",'start_ms':start,'duration_ms':end-start})
transitions=[];sfx=[]
for a in [6,9,12,15,18,22]:
    boundary=scene[a]['start_ms']
    transitions.append({'from':scene[a-1]['id'],'to':scene[a]['id'],'source':'vimo://7317281163750412801','duration_ms':167})
    sfx.append({'label':'transition '+scene[a-1]['id']+' to '+scene[a]['id'],'source':'sid://6817674819585181698','start_ms':boundary-250,'duration_ms':1000,'volume':0.045})
for t,label in [(3800,'charging icon'),(50900,'magnet aligned'),(65820,'phone returns to pad')]:
    sfx.append({'label':label,'source':'sid://6873506883139799041','start_ms':t,'duration_ms':1000,'volume':0.06})
sfx.append({'label':'illustrative field reveal, not a real charging sound','source':'sid://7042278335832934402','start_ms':21080,'duration_ms':1000,'volume':0.035})
recipe={'scenes':scene,'duration_ms':67333,'transitions':transitions,'sound_effects':sfx,'caption_words':141,'voice_over_unchanged':True,'caption_source':'word_captions.json','session_id':'789dbe48-718b-4631-a82a-dc00fb4f1b1b','status':'Prepared; not applied or cloud-saved'}
(P/'edit_recipe.json').write_text(json.dumps(recipe,indent=2));shutil.copy2('D:/Anim/arsip/productions/capcut_wireless_edit_v001/word_captions.json',P/'word_captions.json')
print('CAPCUT_V002_RECIPE_PREPARED',len(scene),len(transitions),len(sfx))
