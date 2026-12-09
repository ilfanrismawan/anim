"""Prepare an insert on a complete selected baseline using CapCut atomic APIs.

The local import seed is available only after explicit user authorization to
restore it. This script never writes a cloud draft or an integration receipt.
"""
from pathlib import Path
import json,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic'
sys.path.insert(0,'C:/Users/user/.codex/plugins/cache/CapCut/CapCut/0.2.7/skills/capcut-stdraft-builder/scripts')
from apply_materials import apply_video
from manage_materials import update_placement
arg=sys.argv[1] if len(sys.argv)>1 else 'A_fingertip'
baseline=Path(sys.argv[2]) if len(sys.argv)>2 else B/'reports/11_final/capcut_ready_draft.json'
draft=json.loads(baseline.read_text(encoding='utf-8-sig'))
assert len([s for s in draft['segments'] if s.get('type')=='TEXT'])==119,'Incomplete caption baseline'
assert len([s for s in draft['segments'] if s.get('type')=='VIDEO'])>=7
clip=json.loads((R/(arg+'_uploaded.json')).read_text(encoding='utf-8-sig'))
assert clip['set_public_success'] and not any(s.get('attributes',{}).get('source')=='vid://'+clip['vid'] for s in draft['segments'])
for segment in list(draft['segments']):
 if segment.get('type')=='TEXT' and segment.get('parent_id') in [s['id'] for s in draft['segments'] if s.get('type')=='DRAFT']:
  draft=update_placement(draft,segment['id'],layout={'layer':2})['draft']
result=apply_video(draft,source='vid://'+clip['vid'],start_ms=clip['timeline_start_ms'],duration_ms=clip['duration_ms'],source_start_ms=0,volume=0.,layer=1)
out=result['draft'];assert result['check_result']['valid'];assert len([s for s in out['segments'] if s.get('type')=='TEXT'])==119
for segment in draft['segments']:
 if segment.get('type') in ['AUDIO','VIDEO']:assert segment in out['segments'],'An existing media segment changed'
payload={'baseline_file':str(baseline),'needs_explicit_restore_authorization':not (baseline.name=='capcut_server_baseline.json'),'insert_segment_id':result['added_segment_ids'][0],'validation':result['check_result'],'cloud_saved':False}
(R/(arg+'_prepared_draft.json')).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(R/(arg+'_prepared_validation.json')).write_text(json.dumps(payload,indent=2),encoding='utf-8')
print(json.dumps({'videos':len([s for s in out['segments'] if s.get('type')=='VIDEO']),'captions':119,'valid':True,'cloud_saved':False,'requires_restore_authorization':payload['needs_explicit_restore_authorization']}))
