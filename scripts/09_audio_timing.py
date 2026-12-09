"""Task09 audio inventory and transparent, reversible narration timing."""
from pathlib import Path
import json,sys,subprocess,hashlib,wave
BASE=Path(__file__).resolve().parents[1];VOICE=Path('C:/Users/user/Downloads/Voice Over.mp3')
def ffmpeg():
 sys.path.insert(0,str(BASE/'_build/field_deps'));import imageio_ffmpeg;return imageio_ffmpeg.get_ffmpeg_exe()
def prepare_audio(mode='NATURAL'):
 out=BASE/'audio';out.mkdir(exist_ok=True);original=out/'09_voice_original.mp3'
 if not original.exists():original.write_bytes(VOICE.read_bytes())
 cuts=[0.,7.42,17.12,25.10,33.51,40.08,45.94,53.707755]
 durations=[cuts[i+1]-cuts[i] for i in range(6)]+[60-cuts[6]] if mode=='NATURAL' else [7,8,9,12,11,8,5]
 assert abs(sum(durations)-60)<1e-5
 filters=[];labels=[];records=[];time=0
 for i,d in enumerate(durations):
  source_len=cuts[i+1]-cuts[i];speed=max(1.,source_len/(d-.08)) if mode!='NATURAL' else 1.;filters.append(f'[0:a]atrim=start={cuts[i]}:end={cuts[i+1]},asetpts=PTS-STARTPTS,atempo={speed},apad,atrim=duration={d}[a{i}]');labels.append(f'[a{i}]');records.append({'shot':i+1,'source_start_seconds':cuts[i],'source_end_seconds':cuts[i+1],'output_start_seconds':round(time,6),'output_end_seconds':round(time+d,6),'tempo_factor':speed,'added_hold_seconds':max(0,d-source_len/speed)});time+=d
 filters.append(''.join(labels)+'concat=n=7:v=0:a=1[out]')
 if mode=='NATURAL':filters=['[0:a]apad,atrim=duration=60[out]']
 output=out/'09_voice_timed.wav';cmd=[ffmpeg(),'-y','-i',str(original),'-filter_complex',';'.join(filters),'-map','[out]','-ar','48000','-ac','1','-c:a','pcm_s16le',str(output)];subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 with wave.open(str(output)) as w:duration=w.getnframes()/w.getframerate();assert duration==60.
 data={'source':str(VOICE),'source_sha256':hashlib.sha256(VOICE.read_bytes()).hexdigest(),'source_duration_seconds':cuts[-1],'timed_audio':str(output),'timed_duration_seconds':duration,'timing_mode':mode,'source_boundary_method':'Local Whisper ASR phrase timestamps with nearby measured silence boundaries; approximate semantic alignment, no authoritative subtitles.','chapters':records,'transcription':'reports/09_voice_transcript_asr.json','music':'none','sound_effects':'none; no licensed cues identified for this narration'};(BASE/'reports/09_audio_timing.json').write_text(json.dumps(data,indent=2));return data
if __name__=='__main__':print(json.dumps(prepare_audio(sys.argv[1] if len(sys.argv)>1 else 'NATURAL'),indent=2))
