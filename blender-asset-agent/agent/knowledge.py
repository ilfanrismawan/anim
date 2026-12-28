"""Read the user's educational-3d-director skill (or any skill folder of Markdown files) and retrieve the parts that
matter for one asset request. Small local models have small context windows, so instead of pasting ~45 KB of skill
text we split it by headings and pick the best-matching sections under a character budget (stdlib BM25).

The skill folder is read live (never copied), so edits to the skill are picked up on the next run."""
import math, pathlib, re

DEFAULT_SKILL = pathlib.Path.home() / ".claude" / "skills" / "educational-3d-director"
# sections that are always useful for building a single asset (matched on file name + heading text)
ALWAYS = [("asset-contract.md", "Coordinates"), ("asset-contract.md", "Scientific honesty"),
          ("science-and-story.md", "Mechanical processes")]
# files about editing, narration or tooling are not useful when the task is building one 3D asset
SKIP_FOR_ASSETS = {"capcut-editorial.md", "capcut-first-workflow.md", "postproduction.md", "codex-claude-usage.md",
                   "plain-language.md", "fact-research.md"}
ASSET_INTENT = ("asset mechanism cutaway layers components internal parts scale exaggeration material separation "
                "silhouette readable mobile vertical clean frames no text labels conceptual illustration niche")
STOP = set("a an the and or of to in on for with by is are be as at it this that from into not no do does any all "
           "use used using only must should can may each per than then when if".split())


def _tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 1]


def load_sections(skill_dir=DEFAULT_SKILL, max_chars=1400):
    skill_dir = pathlib.Path(skill_dir)
    files = [skill_dir / "SKILL.md"] + sorted((skill_dir / "references").glob("*.md"))
    sections = []
    for f in files:
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        parts = re.split(r"(?m)^(#{1,3} .*)$", text)
        head, buf = f.stem, ""
        chunks = []
        for p in parts:
            if re.match(r"^#{1,3} ", p or ""):
                if buf.strip():
                    chunks.append((head, buf.strip()))
                head, buf = p.lstrip("# ").strip(), ""
            else:
                buf += p
        if buf.strip():
            chunks.append((head, buf.strip()))
        for h, body in chunks:
            for i in range(0, len(body), max_chars):   # split very long sections
                sections.append({"file": f.name, "heading": h, "text": body[i:i + max_chars]})
    return sections


def retrieve(query, skill_dir=DEFAULT_SKILL, budget_chars=2400, k=5):
    """Return (markdown_text, list_of_section_labels) relevant to `query`, always including core asset rules."""
    secs = [s for s in load_sections(skill_dir) if s["file"] not in SKIP_FOR_ASSETS]
    query = f"{query} {ASSET_INTENT}"
    if not secs:
        return "", []
    docs = [_tokens(s["heading"] + " " + s["text"]) for s in secs]
    n, avg = len(docs), sum(len(d) for d in docs) / max(1, len(docs))
    df = {}
    for d in docs:
        for t in set(d):
            df[t] = df.get(t, 0) + 1
    q = _tokens(query)
    scores = []
    for i, d in enumerate(docs):
        s = 0.0
        for t in q:
            tf = d.count(t)
            if tf:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(d) / avg))
        scores.append(s)
    picked = []
    for fname, head in ALWAYS:
        for i, s in enumerate(secs):
            if s["file"] == fname and head.lower() in s["heading"].lower() and i not in picked:
                picked.append(i)
                break
    for i in sorted(range(n), key=lambda i: -scores[i]):
        if len(picked) >= len(ALWAYS) + k or scores[i] <= 0:
            break
        if i not in picked:
            picked.append(i)
    out, used, labels = [], 0, []
    for i in picked:
        s = secs[i]
        block = f"[{s['file']} › {s['heading']}]\n{s['text'].strip()}\n"
        if used + len(block) > budget_chars:
            continue
        out.append(block); used += len(block); labels.append(f"{s['file']} › {s['heading']}")
    return "\n".join(out), labels


if __name__ == "__main__":
    import sys
    text, labels = retrieve(" ".join(sys.argv[1:]) or "satellite with solar panels for an orbit explainer")
    print("\n".join(labels)); print("---"); print(text[:1500])
