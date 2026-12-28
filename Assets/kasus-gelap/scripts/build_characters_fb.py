"""Memuat foto-bertiga/scripts/build_characters.py apa adanya (nama modul berbeda supaya tidak bentrok)."""
import importlib.util, pathlib, sys
_p = pathlib.Path(__file__).resolve().parents[3] / "video/foto-bertiga/scripts"
if str(_p) not in sys.path: sys.path.append(str(_p))
_s = importlib.util.spec_from_file_location("_fb_build_characters", _p / "build_characters.py")
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
