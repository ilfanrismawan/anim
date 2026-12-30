"""Storyboard, shot_plan.json, dan shot_timing.json dari D di shots.py (tanpa Blender): python scripts/buat_storyboard.py"""
import ast,json,re
from pathlib import Path
A=Path(__file__).resolve().parents[1]; src=(A/"scripts/shots.py").read_text(encoding="utf8"); D=ast.literal_eval(src[src.index("D = {")+4:src.index("\n}\n")+2]); ID=list(D); N=7606; R=[]
for i,k in enumerate(ID):
    a=round(D[k][0]*60); b=round(D[ID[i+1]][0]*60) if i+1<len(ID) else N; f=re.search(rf"def {k}\(.*?(?=\ndef |\n\n)",src,re.S).group(0); c=f[f.rindex("kamera("):]; L=[int(x) for x in re.findall(r"(\d\d)\)(?=[,\]])",c)] or [int(x) for x in re.findall(r", (\d\d)[,)]",c)]
    R.append((k,a,b,*D[k][1:],L[0] if L else 40,L[-1] if L else 40))
assert R[0][1]==0 and all(x[2]==y[1] for x,y in zip(R,R[1:])) and R[-1][2]==N
H=A/"postproduction/capcut_handoff"; H.mkdir(parents=True,exist_ok=True)
(H/"shot_timing.json").write_text(json.dumps({"fps":60,"total_frames":N,"shots":[{"shot":r[0],"start_frame":r[1],"end_frame":r[2]} for r in R]},indent=1),encoding="utf8")
(A/"shot_plan.json").write_text(json.dumps({"fps":60,"timing":"vo","total_frames":N,"shots":[{"id":k,"start_frame":a+1,"end_frame":b,"narration":vo,"purpose":info,"new_information":info,"shot_size":uk,"angle":sd,"angle_family":sd.split()[0],"lens_mm":l0,"camera_move":gr,"focal_target":info,"subject_screen_pos":ps,"composition_rule":"titik sepertiga atas" if ps[0]!=.5 else "tengah: konfrontasi/deadpan/simetri","camera_angle_reason":info,"camera_movement_reason":gr,"sfx":sf,"transition_intent":"potong langsung","reveal_technique":"none"} for k,a,b,vo,info,uk,sd,gr,ps,sf,l0,l1 in R]},ensure_ascii=False,indent=1),encoding="utf8")
o=["# Storyboard: Beringin malam tahun baru","","Jalur B Hiburan. 51 shot, 7.606 frame, 60 fps, 1080x1920. Waktu dikunci dari Whisper `voice over.mp3`. Dibuat oleh `scripts/buat_storyboard.py` dari data di `scripts/shots.py`; ubah di sana, bukan di sini.","",
"- **Konflik frame 1:** korek SUDAH menyala di tangan Asep tepat di sebelah papan DILARANG, Abel panik di belakangnya.","- **Konflik VO <=2 dtk:** \"Di kampung ini, dilarang menyalakan api...\"","- Tanpa teks hook, tanpa CTA, tanpa gore/jumpscare. Hening total di INNAMAA (61,9-63,95) dan saat suara Abel hilang (91,45-92,7).","- Setup dan bayaran: tangan di tengkuk (S16) ternyata Asep (S27); akar merayap (S05, S13, S20) ternyata yang memegang kaki (S28), lalu menjadi jurig (S30-S31); kembang api yang dilarang malah menyelamatkan mereka (S41).","",
"| Shot | Waktu | VO | Yang terjadi | Ukuran, sudut | Lensa | Kamera | Subjek (x, y) | SFX |","|---|---|---|---|---|---|---|---|---|"]
for k,a,b,vo,info,uk,sd,gr,ps,sf,l0,l1 in R: o.append(f"| {k} | {a/60:.2f}-{b/60:.2f} | {vo} | {info} | {uk}, {sd} | {l0}{'-'+str(l1) if l1!=l0 else ''} | {gr} | {ps[0]:.2f}, {ps[1]:.2f} | {sf} |")
o+=["","## QC Komposisi","Kamera diarahkan dengan `compose_camera.aim_at_screen` tiap 2 frame. Hasil cek contact sheet ada di `qa/STATUS.md`.",""]; (A/"storyboard.md").write_text("\n".join(o),encoding="utf8"); print(len(R),"shot, rata-rata",round(N/60/len(R),2),"dtk; terpendek",min((r[2]-r[1],r[0]) for r in R))
