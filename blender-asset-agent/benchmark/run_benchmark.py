"""Run the agent on every benchmark prompt and summarise the results, so model / prompt / DSL changes can be
compared on the same set. The benchmark prompts must NEVER be used as training data.

python benchmark/run_benchmark.py --tag qwen7b_base --coder-model qwen2.5-coder:7b [--critic-model qwen2.5vl:7b]
       [--ids furn_01 kitch_01] [--iters 3] [--coder-url http://127.0.0.1:11434/v1]
python benchmark/run_benchmark.py --summary-only --tag qwen7b_base       # re-print a finished run
Results: benchmark/results/<tag>/summary.json (+ per-prompt runs under runs/bench_<tag>_<id>/)."""
import argparse, json, pathlib, statistics, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROMPTS = [json.loads(l) for l in (ROOT / "benchmark" / "prompts.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def summarise(tag):
    rows = []
    for p in PROMPTS:
        run = ROOT / "runs" / f"bench_{tag}_{p['id']}"
        recs = sorted(run.glob("iter_*/record.json"))
        if not recs:
            continue
        its = [json.loads(r.read_text(encoding="utf-8")) for r in recs]
        passed = next((r["iter"] for r in its if r["ok"] and not (r["checks"] or {}).get("issues") and r["score"] >= 7.5), None)
        rows.append({"id": p["id"], "category": p["category"], "iterations": len(its),
                     "ran_first_try": bool(its[0]["ok"]), "any_ran": any(r["ok"] for r in its),
                     "passed_at": passed, "best_score": max(r["score"] for r in its),
                     "minutes": round(sum(r["seconds"] for r in its) / 60, 1)})
    n = len(rows)
    if not n:
        return {"tag": tag, "prompts": 0}
    s = {"tag": tag, "prompts": n,
         "ran_first_try_%": round(100 * sum(r["ran_first_try"] for r in rows) / n, 1),
         "any_ran_%": round(100 * sum(r["any_ran"] for r in rows) / n, 1),
         "passed_%": round(100 * sum(r["passed_at"] is not None for r in rows) / n, 1),
         "mean_iterations_to_pass": round(statistics.mean([r["passed_at"] for r in rows if r["passed_at"]]), 2)
         if any(r["passed_at"] for r in rows) else None,
         "mean_best_score": round(statistics.mean(r["best_score"] for r in rows), 2),
         "total_minutes": round(sum(r["minutes"] for r in rows), 1), "rows": rows}
    out = ROOT / "benchmark" / "results" / tag
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--coder-model"); ap.add_argument("--critic-model")
    ap.add_argument("--coder-url", default="http://127.0.0.1:11434/v1"); ap.add_argument("--critic-url", default="http://127.0.0.1:11434/v1")
    ap.add_argument("--ids", nargs="*"); ap.add_argument("--iters", type=int, default=3)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args()
    if not a.summary_only:
        if not a.coder_model:
            ap.error("--coder-model is required unless --summary-only")
        for p in PROMPTS:
            if a.ids and p["id"] not in a.ids:
                continue
            cmd = [sys.executable, str(ROOT / "agent" / "agent.py"), "--prompt", p["prompt"], "--name", f"bench_{a.tag}_{p['id']}",
                   "--iters", str(a.iters), "--coder-url", a.coder_url, "--coder-model", a.coder_model, "--res", "384", "--samples", "16"]
            if a.critic_model:
                cmd += ["--critic-url", a.critic_url, "--critic-model", a.critic_model]
            t = time.time()
            subprocess.run(cmd)
            print(f"== {p['id']} done in {(time.time() - t) / 60:.1f} min", flush=True)
    s = summarise(a.tag)
    print(json.dumps({k: v for k, v in s.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
