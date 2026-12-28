"""QR asli (versi 3, level H, mask 0 = papan catur) -> scripts/qr.json. Butuh: segno."""
import json, pathlib, segno
def m(teks):
    q = segno.make(teks, version=3, error="h", mask=0, micro=False, boost_error=False)
    return [[int(c) for c in r] for r in q.matrix]
out = dict(paket=m("PAKET MANEH, PAGER IJO"), amplop=m("INNAMAA SYUDUDUU!!"))
pathlib.Path(__file__).with_name("qr.json").write_text(json.dumps(out)); print(len(out["paket"]), "modul")
