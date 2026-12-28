"""Hold a temporary Windows system-sleep request only while this render supervisor exists."""
import ctypes,time,json
from pathlib import Path
R=Path('D:/Anim/arsip/reports/11_final');pid=int((R/'supervisor.pid').read_text());kernel=ctypes.windll.kernel32;kernel.OpenProcess.restype=ctypes.c_void_p;kernel.OpenProcess.argtypes=[ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];kernel.GetExitCodeProcess.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_ulong)];kernel.CloseHandle.argtypes=[ctypes.c_void_p];handle=kernel.OpenProcess(0x1000,False,pid)
if not handle:raise SystemExit('Supervisor not running')
try:
 kernel.SetThreadExecutionState(0x80000001)
 while True:
  code=ctypes.c_ulong();ok=kernel.GetExitCodeProcess(handle,ctypes.byref(code))
  if not ok or code.value!=259:break
  time.sleep(30)
finally:kernel.SetThreadExecutionState(0x80000000);kernel.CloseHandle(handle)
