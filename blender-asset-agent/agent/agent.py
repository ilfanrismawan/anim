"""Blender asset agent: write -> guard -> run in headless Blender -> checks + fixed-camera renders -> critique -> repeat.
Every iteration is appended to dataset/trajectories.jsonl (prompt, code, errors, checks, critique, score) so the
runs double as training data for later SFT / RL of an open-weight model.

Examples
  # with any OpenAI-compatible server (Ollama shown) as coder and a vision model as critic
  python agent/agent.py --prompt "a mid-century wooden armchair with fabric cushions" --name armchair \
      --coder-url http://localhost:11434/v1 --coder-model qwen2.5-coder:14b \
      --critic-url http://localhost:11434/v1 --critic-model qwen2.5vl:7b --iters 4
  # offline / no model: feed hand-written iterations to exercise the whole loop
  python agent/agent.py --prompt "a small wooden stool" --name stool --manual examples/stool_v1.py examples/stool_v2.py
"""
import argparse, ast, datetime, json, pathlib, re, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import guard  # noqa: E402
import knowledge  # noqa: E402
from llm import ChatModel, image_part  # noqa: E402

DEFAULT_BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
PASS_SCORE = 7.5


# ---------------------------------------------------------------------------- prompt building
def api_reference():
    """Signature + first docstring line of every public am3d function (keeps the prompt in sync with the code)."""
    tree = ast.parse((ROOT / "asset_lib" / "am3d.py").read_text(encoding="utf-8"))
    lines = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"):
            sig = ast.unparse(n.args)
            doc = (ast.get_docstring(n) or "").splitlines()[0] if ast.get_docstring(n) else ""
            lines.append(f"- am3d.{n.name}({sig}) — {doc}")
    return "\n".join(lines)


def coder_system():
    return (ROOT / "prompts" / "coder_system.md").read_text(encoding="utf-8").replace("{API}", api_reference())


def art_brief(model, prompt, skill_dir):
    """Art-director step: retrieve relevant skill knowledge, ask for a JSON design brief (style, palette, parts)."""
    skill_text, labels = knowledge.retrieve(prompt, skill_dir) if skill_dir else ("(no handbook available)", [])
    sysmsg = (ROOT / "prompts" / "art_director_system.md").read_text(encoding="utf-8").replace("{SKILL}", skill_text)
    raw = model.chat([{"role": "system", "content": sysmsg}, {"role": "user", "content": f"Asset request: {prompt}"}])
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        brief = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        brief = None
    return {"brief": brief, "raw": None if brief else raw[:2000], "skill_sections": labels}


def brief_text(brief):
    """Compact human-readable version of the brief for the coder prompt."""
    b = brief or {}
    lines = [f"Concept: {b.get('concept', '')}", f"Style: {b.get('style', '')}",
             f"Dimensions (cm): {b.get('dimensions_cm', '')}", f"Silhouette: {b.get('silhouette', '')}"]
    for p in b.get("parts", [])[:12]:
        lines.append(f"- part {p.get('name')}: {p.get('shape')} | size {p.get('size_cm')} | {p.get('material')} {p.get('color')}")
    if b.get("palette"):
        lines.append("Palette: " + ", ".join(f"{c.get('hex')} ({c.get('role')}: {c.get('use')})" for c in b["palette"]))
    for key in ("focal_detail", "imperfections", "educational_notes", "avoid"):
        if b.get(key):
            v = b[key]
            lines.append(f"{key.replace('_', ' ').capitalize()}: {'; '.join(v) if isinstance(v, list) else v}")
    return "\n".join(lines)


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return max(blocks, key=len).strip() if blocks else text.strip()


# ---------------------------------------------------------------------------- execution
def run_blender(blender, code_path, out_dir, res, samples, timeout=600):
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [blender, "-b", "--factory-startup", "--python", str(ROOT / "blender_side" / "run_and_render.py"),
           "--", str(code_path), str(out_dir), str(res), str(samples)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Blender timed out after {timeout}s (infinite loop or too heavy?)", "checks": {}, "renders": []}
    rj = out_dir / "result.json"
    if not rj.exists():
        tail = "\n".join((p.stdout + p.stderr).splitlines()[-25:])
        return {"ok": False, "error": f"Blender crashed (exit {p.returncode}).\n{tail}", "checks": {}, "renders": []}
    return json.loads(rj.read_text(encoding="utf-8"))


def contact_sheet(renders, path):
    try:
        from PIL import Image
        ims = [Image.open(r).convert("RGB") for r in renders]
        w, h = ims[0].size
        sheet = Image.new("RGB", (w * 2, h * 2))
        for i, im in enumerate(ims[:4]):
            sheet.paste(im, ((i % 2) * w, (i // 2) * h))
        sheet.save(path)
        return str(path)
    except Exception as e:  # PIL missing is not fatal
        return f"(no contact sheet: {e})"


# ---------------------------------------------------------------------------- critique + score
def brief_size_issue(result, brief):
    """Compare the built bounding box with the art director's dimensions (catches swapped/oversized arguments)."""
    try:
        d = brief["brief"]["dimensions_cm"]
        want = [float(d["width"]), float(d["depth"]), float(d["height"])]
        got = result["checks"]["dims_m"]
    except (TypeError, KeyError, ValueError):
        return None
    bad = [f"{lab} is {g * 100:.1f} cm but the brief says {w:g} cm" for lab, w, g in
           zip(("width (X)", "depth (Y)", "height (Z)"), want, got) if w > 0 and not 0.7 <= g * 100 / w <= 1.45]
    if not bad:
        return None
    return ("Size does not match the design brief: " + "; ".join(bad) +
            ". Check every part's size and position: a radius, thickness or offset is probably too large.")


def heuristic_critique(result):
    """Used when no vision model is configured: scores only what the checks can measure."""
    issues = list(result.get("checks", {}).get("issues", []))
    craft = max(0.0, 9.0 - 2.0 * len(issues))
    # check issues are already reported verbatim in the feedback; the heuristic adds no visual opinions
    return {"prompt_match": None, "proportions": None, "craft": craft, "materials": None, "aesthetic": None,
            "issues": [], "fixes": [], "source": "heuristic (no VLM configured: visual quality NOT judged)"}


def vlm_critique(critic, prompt, result):
    sysmsg = (ROOT / "prompts" / "critic_system.md").read_text(encoding="utf-8")
    content = [{"type": "text", "text": f"Asset request: {prompt}\n\nGeometry checks:\n{json.dumps(result['checks'], indent=1)}\n\n"
                "The image is a 2x2 grid of the four fixed review views: top-left front 3/4, top-right side, "
                "bottom-left back 3/4, bottom-right high 3/4."}]
    # one grid image instead of four keeps the request inside small local context windows (4k tokens)
    sheet = pathlib.Path(result["renders"][0]).parent / "review_sheet.png"
    if not sheet.exists():
        contact_sheet(result["renders"], sheet)
    content.append(image_part(sheet, max_side=768))
    raw = critic.chat([{"role": "system", "content": sysmsg}, {"role": "user", "content": content}])
    m = re.search(r"\{.*\}", raw, re.S)
    crit = json.loads(m.group(0)) if m else {"issues": ["critic returned no JSON"], "fixes": [], "raw": raw[:500]}
    crit["source"] = "vlm"
    return crit


def score(result, crit):
    if not result.get("ok"):
        return 0.0
    keys = ["prompt_match", "proportions", "craft", "materials", "aesthetic"]
    vals = [float(crit[k]) for k in keys if isinstance(crit.get(k), (int, float))]
    s = sum(vals) / len(vals) if vals else 5.0
    s -= 0.5 * len(result["checks"].get("issues", []))          # hard checks always cost points
    return round(max(0.0, min(10.0, s)), 2)


def feedback_text(guard_problems, result, crit):
    parts = []
    if guard_problems:
        parts.append("The script was rejected before running:\n- " + "\n- ".join(guard_problems))
    elif not result.get("ok"):
        parts.append(f"The script failed in Blender:\n{result.get('error')}")
    else:
        c = result["checks"]
        parts.append(f"It ran. Dimensions (m): {c['dims_m']}, faces: {c['faces']}, meshes: {c['meshes']}.")
        if c["issues"]:
            parts.append("Automatic checks found:\n- " + "\n- ".join(c["issues"]))
        if c.get("warnings"):
            parts.append("API warnings (fix these in your code):\n- " + "\n- ".join(c["warnings"]))
        if crit.get("issues"):
            parts.append("Art director notes:\n- " + "\n- ".join(crit["issues"]))
        if crit.get("fixes"):
            parts.append("Requested fixes:\n- " + "\n- ".join(crit["fixes"]))
    parts.append("Return the complete corrected script.")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------- main loop
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--name", required=True, help="run name (folder under runs/)")
    ap.add_argument("--iters", type=int, default=4)
    ap.add_argument("--coder-url"); ap.add_argument("--coder-model")
    ap.add_argument("--critic-url"); ap.add_argument("--critic-model")
    ap.add_argument("--manual", nargs="*", help="pre-written scripts used as successive iterations (no LLM)")
    ap.add_argument("--revise-from", help="existing asset.py to revise instead of starting from scratch")
    ap.add_argument("--instruction", default="", help="what to change when using --revise-from")
    ap.add_argument("--art-director", action="store_true", help="write a design brief (skill-informed) before coding")
    ap.add_argument("--skill-dir", default=str(knowledge.DEFAULT_SKILL), help="skill folder used as studio handbook")
    ap.add_argument("--blender", default=DEFAULT_BLENDER)
    ap.add_argument("--res", type=int, default=512); ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args()

    if not a.manual and not (a.coder_url and a.coder_model):
        ap.error("give --coder-url and --coder-model, or --manual scripts")
    coder = ChatModel(a.coder_url, a.coder_model) if not a.manual else None
    critic = ChatModel(a.critic_url, a.critic_model, temperature=0.0) if a.critic_url and a.critic_model else None

    run_dir = ROOT / "runs" / a.name
    run_dir.mkdir(parents=True, exist_ok=True)
    dataset = ROOT / "dataset" / "trajectories.jsonl"
    dataset.parent.mkdir(exist_ok=True)
    messages = [{"role": "system", "content": coder_system()}, {"role": "user", "content": f"Build this asset: {a.prompt}"}]
    brief = None
    if a.art_director and not a.manual and not a.revise_from:
        t0 = time.time()
        brief = art_brief(coder, a.prompt, a.skill_dir if pathlib.Path(a.skill_dir).exists() else None)
        brief["seconds"] = round(time.time() - t0, 1)
        (run_dir / "brief.json").write_text(json.dumps(brief, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[brief] {'ok' if brief['brief'] else 'unparsed'} in {brief['seconds']}s, handbook sections: {brief['skill_sections']}")
        if brief["brief"]:
            messages[1]["content"] += ("\n\nFollow this design brief from the art director (use its sizes, part list and "
                                       "palette; pass the hex colors directly to am3d materials):\n" + brief_text(brief["brief"]))
    if a.revise_from:
        prev = pathlib.Path(a.revise_from).read_text(encoding="utf-8")
        messages += [{"role": "assistant", "content": f"```python\n{prev}\n```"},
                     {"role": "user", "content": f"Revise this asset: {a.instruction}\n"
                                                 "Keep everything that is not mentioned. Return the complete corrected script."}]
    iters = len(a.manual) if a.manual else a.iters
    best = None

    for k in range(1, iters + 1):
        it_dir = run_dir / f"iter_{k:02d}"
        t0 = time.time()
        if a.manual:
            reply = "```python\n" + pathlib.Path(a.manual[k - 1]).read_text(encoding="utf-8") + "\n```"
        else:
            reply = coder.chat(messages)
        code = extract_code(reply)
        it_dir.mkdir(parents=True, exist_ok=True)
        code_path = it_dir / "asset.py"
        code_path.write_text(code, encoding="utf-8")

        ok, problems = guard.check(code)
        result = run_blender(a.blender, code_path, it_dir, a.res, a.samples) if ok else {"ok": False, "error": "guard", "checks": {}, "renders": []}
        if result.get("ok"):
            size_issue = brief_size_issue(result, brief) if brief else None
            if size_issue:
                result["checks"]["issues"].append(size_issue)
            critic_prompt = a.prompt
            if brief and brief.get("brief"):
                critic_prompt += "\n\nArt director design brief:\n" + brief_text(brief["brief"])
            crit = vlm_critique(critic, critic_prompt, result) if critic else heuristic_critique(result)
            sheet = contact_sheet(result["renders"], it_dir / "review_sheet.png")
        else:
            crit, sheet = {"issues": [], "fixes": [], "source": "none (did not run)"}, None
        s = score(result, crit)
        fb = feedback_text(problems, result, crit)

        record = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "run": a.name, "iter": k,
                  "prompt": a.prompt, "revision_of": a.revise_from, "instruction": a.instruction or None,
                  "code": code, "guard_problems": problems, "ok": result.get("ok"),
                  "error": result.get("error"), "checks": result.get("checks"), "critique": crit, "score": s,
                  "renders": result.get("renders"), "review_sheet": sheet, "feedback": fb,
                  "brief": (brief or {}).get("brief"),
                  "coder": "manual" if a.manual else a.coder_model, "critic": a.critic_model or "heuristic",
                  "seconds": round(time.time() - t0, 1)}
        (it_dir / "record.json").write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
        with dataset.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"[iter {k}] ok={result.get('ok')} score={s} issues={len(crit.get('issues', []))} -> {it_dir}")

        if best is None or s > best[0]:
            best = (s, k, it_dir)
        if result.get("ok") and s >= PASS_SCORE and not result["checks"]["issues"]:
            print(f"Passed at iteration {k}.")
            break
        messages += [{"role": "assistant", "content": f"```python\n{code}\n```"}, {"role": "user", "content": fb}]

    if best:
        dst = run_dir / "best"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(best[2], dst)
        print(f"Best: iteration {best[1]} score {best[0]} -> {dst}")


if __name__ == "__main__":
    main()
