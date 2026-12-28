"""Validate rendered frame sequence for a shot."""
import sys, json
from pathlib import Path
from PIL import Image
import numpy as np

def run_qa(shot_dir, expected_frames):
    shot_dir = Path(shot_dir).resolve()
    frames = sorted(shot_dir.glob("*.png"))
    
    count = len(frames)
    contiguous = (count == expected_frames) and all(f.stem == f"{i+1:04d}" for i, f in enumerate(frames))
    
    sizes = set()
    blank_frames = []
    identical_consecutive = 0
    prev_arr = None
    step_diffs = []
    luma_mins = []
    luma_maxs = []
    
    for i, p in enumerate(frames):
        im = Image.open(p)
        sizes.add(im.size)
        arr = np.asarray(im.convert("L"), dtype=np.float32)
        
        mean_l = float(np.mean(arr))
        luma_mins.append(mean_l)
        luma_maxs.append(mean_l)
        
        if mean_l < 3.0:
            blank_frames.append(int(p.stem))
            
        if prev_arr is not None:
            diff = float(np.mean(np.abs(arr - prev_arr)))
            step_diffs.append(diff)
            if diff < 0.001:
                identical_consecutive += 1
                
        prev_arr = arr
        
    qa_result = {
        "frames": count,
        "contiguous": contiguous,
        "sizes": [list(s) for s in sorted(sizes)],
        "blank_frames": blank_frames,
        "identical_consecutive": identical_consecutive,
        "luma_min_max": [
            round(min(luma_mins), 1) if luma_mins else 0.0,
            round(max(luma_maxs), 1) if luma_maxs else 0.0
        ],
        "max_step_diff": round(max(step_diffs), 3) if step_diffs else 0.0
    }
    
    out_json = shot_dir.parent / f"{shot_dir.name}_qa.json"
    with open(out_json, "w") as f:
        json.dump(qa_result, f, indent=1)
    print("QA completed:", out_json)
    print(json.dumps(qa_result, indent=1))
    return qa_result

def verdict(shot_dir, r, expected_frames, width=1080, height=1920):
    """Hard failures (exit 1) vs warnings. Visual correctness (e.g. a camera aimed at the ground) still needs a human
    or contact-sheet look: these numbers cannot see composition."""
    import hashlib
    fails, warns = [], []
    if r["frames"] != expected_frames or not r["contiguous"]:
        fails.append(f"frame count/order: {r['frames']} vs {expected_frames}, contiguous={r['contiguous']}")
    if r["sizes"] != [[width, height]]:
        fails.append(f"sizes {r['sizes']} != {width}x{height}")
    if r["blank_frames"]:
        fails.append(f"blank (near-black) frames: {r['blank_frames'][:10]}")
    frames = sorted(Path(shot_dir).glob("*.png"))
    hs = [hashlib.md5(p.read_bytes()).hexdigest() for p in frames]
    exact = sum(a == b for a, b in zip(hs, hs[1:]))
    if exact:
        fails.append(f"{exact} byte-identical consecutive frames (stuck/duplicated render)")
    flat = 0
    for p in frames[::10]:
        a = np.asarray(Image.open(p).convert("L").resize((270, 480)), dtype=np.float32)
        flat += a.std() < 8.0
    if flat > 0.5 * len(frames[::10]):
        # the broken 60 fps SHOT_04 (camera aimed at the ground) measured ~5; normal shots 12-95
        warns.append(f"{flat}/{len(frames[::10])} sampled frames are flat/featureless (luma std < 8): camera may be blocked or mis-aimed")
    if r["identical_consecutive"] > 0.5 * max(1, r["frames"] - 1):
        warns.append(f"{r['identical_consecutive']} near-static steps: confirm the shot is meant to be (almost) locked")
    return fails, warns


if __name__ == "__main__":
    s_dir = sys.argv[1]
    n_frames = int(sys.argv[2])
    result = run_qa(s_dir, n_frames)
    fails, warns = verdict(s_dir, result, n_frames)
    for w in warns:
        print("QA WARN:", w)
    for f in fails:
        print("QA FAIL:", f)
    print("QA RESULT:", "FAIL" if fails else "PASS (technical only; check the contact sheet)")
    sys.exit(1 if fails else 0)
