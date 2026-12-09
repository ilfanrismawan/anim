"""Durable local render/encode supervisor. Does not edit any source asset."""
from pathlib import Path
import subprocess,json,time,sys,os
B=Path(__file__).resolve().parents[1];R=B/'reports/11_final';R.mkdir(exist_ok=True);BLENDER='C:/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe'
with (R/'supervisor.pid').open('w') as stream:stream.write(str(os.getpid()))
with (R/'blender.log').open('a',encoding='utf-8') as log:
 result=subprocess.run([BLENDER,'-b','--python-exit-code','1','--python',str(B/'scripts/11_render_final.py')],stdout=log,stderr=subprocess.STDOUT)
if result.returncode:sys.exit(result.returncode)
with (R/'encoding.log').open('a',encoding='utf-8') as log:
 result=subprocess.run([sys.executable,str(B/'scripts/11_encode_final.py')],stdout=log,stderr=subprocess.STDOUT)
sys.exit(result.returncode)
