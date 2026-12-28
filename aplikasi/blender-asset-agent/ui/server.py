"""Local chat UI server for the Blender asset agent (Python stdlib only, binds to 127.0.0.1).

python ui/server.py [--port 8765]     then open http://127.0.0.1:8765

One job runs at a time (Blender + a local LLM already saturate this PC). The server launches agent/agent.py as a
subprocess and turns its run folder into chat events: status ("mengetik…"), one bubble per iteration with the
review render, and a final bubble. Type "/demo" to replay the hand-written stool example without any model."""
import argparse, datetime, json, mimetypes, pathlib, re, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
UI = ROOT / "ui"
HISTORY = UI / "history.jsonl"
OLLAMA = "http://127.0.0.1:11434"
CODER, CRITIC = "am3d-coder-8k", "am3d-critic-8k"   # 8K-context variants of qwen2.5-coder:7b / qwen2.5vl:7b
PREFS = ROOT / "dataset" / "preferences.jsonl"

LOCK = threading.Lock()
JOBS = {}          # id -> job dict
CURRENT = {"id": None}


def now():
    return datetime.datetime.now().strftime("%H:%M")


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:28] or "aset"
    return f"chat_{datetime.datetime.now():%m%d_%H%M%S}_{s}"


def rel_url(path):
    return "/runs/" + pathlib.Path(path).resolve().relative_to(RUNS.resolve()).as_posix()


def emit(job, ev):
    ev.setdefault("time", now())
    with LOCK:
        job["events"].append(ev)


def iteration_event(name, it_dir, k):
    rec = json.loads((it_dir / "record.json").read_text(encoding="utf-8"))
    checks = rec.get("checks") or {}
    crit = rec.get("critique") or {}
    sheet = it_dir / "review_sheet.png"
    return {"type": "iter", "iter": k, "ok": rec.get("ok"), "score": rec.get("score"),
            "passed": bool(rec.get("ok")) and not checks.get("issues") and rec.get("score", 0) >= 7.5,
            "dims": checks.get("dims_m"), "faces": checks.get("faces"),
            "issues": checks.get("issues") or [], "critic": crit.get("issues") or [],
            "critic_source": crit.get("source"), "error": (rec.get("error") or "")[-600:] or None,
            "guard": rec.get("guard_problems") or [], "seconds": rec.get("seconds"),
            "image": rel_url(sheet) if sheet.exists() else None,
            "code": rel_url(it_dir / "asset.py"), "blend": rel_url(it_dir / "asset.blend") if (it_dir / "asset.blend").exists() else None,
            "run": name}


def watch(job):
    """Translate the agent's run folder into chat events while the subprocess runs."""
    run = RUNS / job["name"]
    seen, last_status, brief_sent = set(), None, False
    while True:
        alive = job["proc"].poll() is None
        if job.get("art") and not brief_sent and (run / "brief.json").exists():
            try:
                b = json.loads((run / "brief.json").read_text(encoding="utf-8"))
                emit(job, {"type": "brief", "brief": b.get("brief"), "raw": b.get("raw"),
                           "sections": b.get("skill_sections", []), "seconds": b.get("seconds")})
                brief_sent = True
            except (json.JSONDecodeError, OSError):
                pass
        k = len(seen) + 1
        it = run / f"iter_{k:02d}"
        if (it / "record.json").exists():
            try:
                emit(job, iteration_event(job["name"], it, k)); seen.add(k)
                continue
            except (json.JSONDecodeError, OSError):
                pass  # still being written
        if (it / "result.json").exists():
            status = f"menilai hasil iterasi {k}…" if job["critic"] else f"memeriksa hasil iterasi {k}…"
        elif (it / "asset.py").exists():
            status = f"membangun di Blender (iterasi {k})…"
        elif job.get("art") and not brief_sent:
            status = "merancang desain (art director)…"
        else:
            status = f"menulis kode (iterasi {k})…"
        if status != last_status:
            with LOCK:
                job["status"] = status
            last_status = status
        if not alive:
            break
        time.sleep(1.0)
    # final events
    log = (run / "_agent_log.txt").read_text(encoding="utf-8", errors="replace") if (run / "_agent_log.txt").exists() else ""
    best = run / "best"
    if best.exists() and (best / "record.json").exists():
        rec = json.loads((best / "record.json").read_text(encoding="utf-8"))
        emit(job, {"type": "done", "run": job["name"], "best_iter": rec.get("iter"), "score": rec.get("score"),
                   "passed": "Passed at iteration" in log,
                   "visual_checked": bool(job.get("critic")),
                   "image": rel_url(best / "review_sheet.png") if (best / "review_sheet.png").exists() else None,
                   "code": rel_url(best / "asset.py"),
                   "blend": rel_url(best / "asset.blend") if (best / "asset.blend").exists() else None,
                   "blend_path": str(best / "asset.blend")})
    else:
        tail = "\n".join(log.strip().splitlines()[-12:])
        if any(k in log for k in ("ConnectionResetError", "ConnectionRefusedError", "URLError", "RemoteDisconnected")):
            text = "Koneksi ke Ollama terputus. Pastikan server Ollama berjalan, lalu kirim ulang permintaanmu."
        elif "timed out" in log:
            text = "Model terlalu lama menjawab (timeout). Coba prompt yang lebih sederhana atau kurangi iterasi."
        else:
            text = "Agen berhenti tanpa hasil."
        emit(job, {"type": "error", "text": text, "detail": tail[-1500:]})
    with LOCK:
        job["running"], job["status"] = False, None
        CURRENT["id"] = None
    with HISTORY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({k: job[k] for k in ("id", "events")}, ensure_ascii=False) + "\n")


def ensure_ollama():
    """Start `ollama serve` in its own console window if it is not running (models in D:\\ollama-models)."""
    if health()["ollama"]:
        return True
    import os
    env = dict(os.environ, OLLAMA_MODELS=os.environ.get("OLLAMA_MODELS", r"D:\ollama-models"))
    try:
        subprocess.Popen(["ollama", "serve"], env=env, creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
    except OSError:
        return False
    for _ in range(20):
        time.sleep(1)
        if health()["ollama"]:
            return True
    return False


def start_job(text, iters, critic, reply_to, art=True):
    with LOCK:
        if CURRENT["id"]:
            return None, "Agen masih mengerjakan permintaan sebelumnya. Tunggu sampai selesai ya."
    demo = text.strip().lower() == "/demo"
    if not demo and not ensure_ollama():
        return None, "Server Ollama tidak bisa dinyalakan. Jalankan `ollama serve` manual, lalu coba lagi."
    name = slug("demo stool" if demo else text)
    run = RUNS / name
    run.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-u", str(ROOT / "agent" / "agent.py"), "--name", name, "--res", "384", "--samples", "16"]
    if demo:
        cmd += ["--prompt", "a small wooden stool", "--manual", str(ROOT / "examples" / "stool_v1.py"), str(ROOT / "examples" / "stool_v2.py")]
        critic = False
        art = False
    else:
        cmd += ["--iters", str(iters), "--coder-url", f"{OLLAMA}/v1", "--coder-model", CODER]
        if critic:
            cmd += ["--critic-url", f"{OLLAMA}/v1", "--critic-model", CRITIC]
        art = art and not reply_to
        if art:
            cmd += ["--art-director"]
        if reply_to:
            prev = RUNS / reply_to["run"] / "best" / "asset.py"
            if not prev.exists():
                return None, "Aset yang dibalas tidak ditemukan lagi."
            cmd += ["--prompt", reply_to["prompt"], "--revise-from", str(prev), "--instruction", text]
        else:
            cmd += ["--prompt", text]
    log = (run / "_agent_log.txt").open("w", encoding="utf-8")
    proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT)
    jid = name
    job = {"id": jid, "name": name, "proc": proc, "critic": critic, "art": art, "running": True,
           "status": "merancang desain (art director)…" if art else "menulis kode (iterasi 1)…",
           "events": [{"type": "user", "text": text, "time": now(), "reply_to": reply_to,
                       "prompt": reply_to["prompt"] if reply_to else ("a small wooden stool" if demo else text)}]}
    with LOCK:
        JOBS[jid] = job
        CURRENT["id"] = jid
    threading.Thread(target=watch, args=(job,), daemon=True).start()
    return job, None


def health():
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=2) as r:
            models = [m["name"] for m in json.loads(r.read().decode())["models"]]
        has = lambda n: any(m == n or m == n + ":latest" for m in models)
        return {"ollama": True, "models": models, "coder": has(CODER), "critic": has(CRITIC), "coder_name": CODER, "critic_name": CRITIC}
    except Exception:
        return {"ollama": False, "models": [], "coder": False, "critic": False}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self.send(200, (UI / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path == "/api/health":
            return self.send(200, health())
        if u.path == "/api/history":
            items = []
            if HISTORY.exists():
                for line in HISTORY.read_text(encoding="utf-8").splitlines()[-30:]:
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
            return self.send(200, {"jobs": items, "current": CURRENT["id"]})
        if u.path == "/api/job":
            q = parse_qs(u.query)
            job = JOBS.get(q.get("id", [""])[0])
            if not job:
                return self.send(404, {"error": "job tidak ditemukan"})
            since = int(q.get("since", ["0"])[0])
            with LOCK:
                return self.send(200, {"events": job["events"][since:], "count": len(job["events"]),
                                       "running": job["running"], "status": job["status"]})
        if u.path.startswith("/runs/"):
            p = (RUNS / u.path[len("/runs/"):]).resolve()
            if RUNS.resolve() not in p.parents or not p.is_file():
                return self.send(404, {"error": "not found"})
            ctype = "text/plain; charset=utf-8" if p.suffix == ".py" else (mimetypes.guess_type(p.name)[0] or "application/octet-stream")
            return self.send(200, p.read_bytes(), ctype)
        self.send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if path == "/api/rate":
            return self.rate(body)
        if path != "/api/chat":
            return self.send(404, {"error": "not found"})
        text = (body.get("text") or "").strip()
        if not text:
            return self.send(400, {"error": "pesan kosong"})
        iters = max(1, min(6, int(body.get("iters", 3))))
        job, err = start_job(text, iters, bool(body.get("critic", True)), body.get("reply_to"), bool(body.get("art", True)))
        if err:
            return self.send(409, {"error": err})
        self.send(200, {"id": job["id"]})


    def rate(self, body):
        """Human preference signal (1–5 stars + optional note) for later DPO / critic training."""
        run, stars = str(body.get("run", "")), int(body.get("stars", 0))
        best = (RUNS / run / "best").resolve()
        if not (1 <= stars <= 5) or RUNS.resolve() not in best.parents or not (best / "record.json").exists():
            return self.send(400, {"error": "penilaian tidak valid"})
        rec = json.loads((best / "record.json").read_text(encoding="utf-8"))
        entry = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "run": run, "prompt": rec.get("prompt"),
                 "instruction": rec.get("instruction"), "stars": stars, "note": (body.get("note") or "")[:500],
                 "auto_score": rec.get("score"), "brief": rec.get("brief"), "code": rec.get("code"),
                 "review_sheet": str(best / "review_sheet.png")}
        PREFS.parent.mkdir(exist_ok=True)
        with PREFS.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return self.send(200, {"ok": True})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    RUNS.mkdir(exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print(f"Chat UI: http://127.0.0.1:{a.port}  (Ctrl+C untuk berhenti)", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
