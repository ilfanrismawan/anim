cd /d/Anim/video/pasukan-gajah/audio
ffmpeg -v error -y -i campuran_uji.wav -filter_complex "[0:a]aformat=channel_layouts=mono,asplit[a][b];[a]showwavespic=s=1600x200:scale=lin:colors=white,format=rgb24[w];[b]showspectrumpic=s=1600x560:legend=0:scale=log:fscale=log:start=25:stop=14000:drange=90,format=rgb24[s];[w][s]vstack,drawgrid=w=200:h=0:t=1:c=cyan@0.6" -frames:v 1 lihat/mix.png
ffmpeg -hide_banner -nostats -i campuran_uji.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|LRA|Peak):"
python - <<'P'
import subprocess,numpy as np
SR=48000
def b(af):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','campuran_uji.wav','-af',af,'-ac','1','-f','f32le','-'],capture_output=True).stdout,'<f4')
x=b('anull');h=b('highpass=f=250:p=2,highpass=f=250:p=2');r=lambda y,i:round(float(20*np.log10(np.sqrt((y[i*SR:(i+1)*SR]**2).mean())+1e-9)))
print('dtk:rms/HP ',' '.join(f'{i}:{r(x,i)}/{r(h,i)}' for i in range(40)))
P
