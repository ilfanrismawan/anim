"""Turn agent trajectories (dataset/trajectories.jsonl) into chat-format SFT data for LoRA fine-tuning.

Two kinds of examples are produced:
  1. "direct": prompt → final passing script (teaches writing correct code in one shot)
  2. "repair": prompt + failing script + runner/critic feedback → next script that passed (teaches fixing)
Benchmark prompts are excluded automatically (they must stay unseen for honest evaluation).

python training/build_sft_dataset.py [--min-score 7.5] [--out training/data]
Output: training/data/sft_train.jsonl, sft_val.jsonl, stats.json  (one {"messages": [...]} per line)"""
import argparse, hashlib, json, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))
from agent import coder_system  # noqa: E402  (same system prompt the agent uses at inference)


def passed(r, min_score):
    return bool(r.get("ok")) and not (r.get("checks") or {}).get("issues") and r.get("score", 0) >= min_score


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min-score", type=float, default=7.5)
    ap.add_argument("--val-frac", type=float, default=0.1)
    ap.add_argument("--out", default=str(ROOT / "training" / "data"))
    a = ap.parse_args()

    bench = {json.loads(l)["prompt"].strip().lower() for l in (ROOT / "benchmark" / "prompts.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    recs = [json.loads(l) for l in (ROOT / "dataset" / "trajectories.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    runs = {}
    for r in recs:
        runs.setdefault((r["run"], r["prompt"]), {})[r["iter"]] = r   # last write wins if a run name was reused

    system = coder_system()
    examples, seen, stats = [], set(), {"records": len(recs), "runs": len(runs), "skipped_benchmark": 0,
                                         "skipped_manual": 0, "direct": 0, "repair": 0, "duplicates": 0}
    for (run, prompt), its in runs.items():
        if prompt.strip().lower() in bench:
            stats["skipped_benchmark"] += 1; continue
        if any(r.get("coder") == "manual" for r in its.values()):
            stats["skipped_manual"] += 1; continue      # hand-written examples are not model behaviour
        if any(r.get("revision_of") for r in its.values()):
            stats["skipped_revision"] = stats.get("skipped_revision", 0) + 1
            continue                                     # chat revisions need their own example format (todo)
        user = f"Build this asset: {prompt}"
        order = sorted(its)
        for k in order:
            r = its[k]
            if not passed(r, a.min_score):
                continue
            h = hashlib.sha1(r["code"].encode()).hexdigest()
            if h in seen:
                stats["duplicates"] += 1; continue
            seen.add(h)
            examples.append({"kind": "direct", "run": run, "messages": [
                {"role": "system", "content": system}, {"role": "user", "content": user},
                {"role": "assistant", "content": f"```python\n{r['code']}\n```"}]})
            stats["direct"] += 1
            prev = its.get(k - 1)
            if prev and not passed(prev, a.min_score):
                examples.append({"kind": "repair", "run": run, "messages": [
                    {"role": "system", "content": system}, {"role": "user", "content": user},
                    {"role": "assistant", "content": f"```python\n{prev['code']}\n```"},
                    {"role": "user", "content": prev["feedback"]},
                    {"role": "assistant", "content": f"```python\n{r['code']}\n```"}]})
                stats["repair"] += 1
            break   # first passing iteration per run is the target

    random.Random(0).shuffle(examples)
    # split by run so the same run never appears in both train and val
    runs_list = sorted({e["run"] for e in examples})
    val_runs = set(runs_list[: max(1, int(len(runs_list) * a.val_frac))]) if len(runs_list) > 1 else set()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for name, subset in (("sft_train.jsonl", [e for e in examples if e["run"] not in val_runs]),
                         ("sft_val.jsonl", [e for e in examples if e["run"] in val_runs])):
        with (out / name).open("w", encoding="utf-8") as fh:
            for e in subset:
                fh.write(json.dumps({"messages": e["messages"]}, ensure_ascii=False) + "\n")
        stats[name] = len(subset)
    (out / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    print(json.dumps(stats, indent=1))
    if stats["direct"] < 500:
        print("NOTE: far too few examples for useful fine-tuning (aim for thousands). Generate more runs first.")


if __name__ == "__main__":
    main()
