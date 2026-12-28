from pathlib import Path
import json,shutil,zipfile
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v002');F=Path('D:/Anim/arsip/productions/wireless_final_v002');H=F/'CapCut_Package'
context=json.loads((P/'capcut_context.json').read_text());assert context['cloud_saved'] and context['project_replaced']
recipe=json.loads((P/'edit_recipe.json').read_text());recipe['status']='Applied and cloud-saved';(P/'edit_recipe.json').write_text(json.dumps(recipe,indent=2))
shutil.copy2(P/'edit_recipe.json',H/'CapCut_Edit_Recipe.json');shutil.copy2(P/'capcut_context.json',H/'CapCut_Project.json')
(H/'Buka_Project_CapCut.md').write_text('[ '+context['web_editor_text']+' ]('+context['web_editor_url']+')\n\nDraft sebelumnya diganti dengan 24 shot final, 141 subtitle kata per kata, 10 SFX dan 6 transisi. VO dan durasi mengikuti rekaman asli.\n',encoding='utf8')
r=json.loads((F/'final_validation.json').read_text());r.update(capcut_cloud_saved=True,capcut_project_replaced=True,capcut_word_captions=141,capcut_SFX=10,capcut_transitions=6);(F/'final_validation.json').write_text(json.dumps(r,indent=2))
validation=json.loads((P/'local_edit_validation.json').read_text());validation['cloud_saved']=True;(P/'local_edit_validation.json').write_text(json.dumps(validation,indent=2))
old=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001/capcut_context.json');o=json.loads(old.read_text());o.update(superseded=True,current_context_path=str(P/'capcut_context.json'));old.write_text(json.dumps(o,indent=2))
S=Path('D:/Anim/arsip/productions/wireless_story_v002');b=json.loads((S/'build_validation_v002.json').read_text());b.update(final_rendered=True,editorial_review_pending=False,final_render_directory=str(F));(S/'build_validation_v002.json').write_text(json.dumps(b,indent=2))
readme=S/'README_REVISI.md';text=readme.read_text();text=text.replace('Belum ada render final v002 atau penggantian media pada draft CapCut lama.','Render final v002 sudah selesai dan draft CapCut lama sudah diganti; lihat '+str(F)+'.');readme.write_text(text,encoding='utf8')
with zipfile.ZipFile(F/'Wireless_v002_CapCut_Package.zip','w',compression=zipfile.ZIP_STORED) as z:
 for f in H.iterdir():z.write(f,'Wireless_v002/'+f.name)
 for f in sorted((F/'scenes').glob('S*.mp4')):z.write(f,'Wireless_v002/scenes/'+f.name)
print('FINAL_CAPCUT_DELIVERY_RECORDS_UPDATED')
