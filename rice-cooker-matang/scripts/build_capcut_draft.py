"""Build a local CapCut Windows desktop draft for "Rice Cooker Matang".

Uses the existing local CapCut 9.8 plain-JSON draft "iPhone Duo Fold" solely as a read-only
schema template (deep-copied with fresh UUIDs; template is untouched).
Timeline:
  - Video track: 21 edit-length MP4 clips (SHOT_01..SHOT_21, 60 fps, 4150 frames = 69.167 s)
    with CapCut transitions ("Tarik Masuk" & "Campur") on key story boundaries
  - Audio 1: audio/voice over.mp3 (unchanged)
  - Audio 2: postproduction/sfx/sfx_scene_stem.wav (scene ambience + mechanical/action SFX)
  - Audio 3: postproduction/sfx/sfx_transition_stem.wav (transition whooshes & sweeps)
  - Audio 4: postproduction/sfx/bgm_calm_ambient.wav (warm BGM, auto-ducked under VO)
  - Text track: 150 word-by-word captions from postproduction/vo_alignment/word_captions.json

CapCut Desktop must be closed while running. Pass --replace to overwrite an existing draft.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

NAME = "Rice Cooker Matang"
TEMPLATE_NAME = "iPhone Duo Fold"
CAPCUT_ROOT = Path(os.environ["LOCALAPPDATA"]) / "CapCut" / "User Data" / "Projects" / "com.lveditor.draft"
TEMPLATE = CAPCUT_ROOT / TEMPLATE_NAME
DST = CAPCUT_ROOT / NAME
PROJ = Path(__file__).resolve().parents[1]
POST = PROJ / "postproduction"
EDIT_DIR = POST / "capcut_handoff" / "edit_length"
VO = PROJ / "audio" / "voice over.mp3"
SFX_SCENE = POST / "sfx" / "sfx_scene_stem.wav"
SFX_TRANS = POST / "sfx" / "sfx_transition_stem.wav"
BGM = POST / "sfx" / "bgm_calm_ambient.wav"
WORDS_JSON = POST / "vo_alignment" / "word_captions.json"
PLAN = PROJ / "shot_plan.json"
US = 1_000_000

# Boundary transitions attached to the outgoing shot (between SHOT_XX and SHOT_XX+1)
SHOT_TRANSITIONS = {
    "SHOT_04": "Campur",        # kitchen -> studio water secret
    "SHOT_05": "Tarik Masuk",   # water secret -> macro boiling
    "SHOT_07": "Campur",        # pot section -> rice grain macro
    "SHOT_10": "Tarik Masuk",   # pot bottom hot -> under-pot sensor
    "SHOT_16": "Campur",        # x-ray circuit cut -> kitchen warm lamp
    "SHOT_18": "Campur",        # kitchen pullback -> hand press close-up
    "SHOT_20": "Campur",        # sensor re-latch -> kitchen outro
}


def nid() -> str:
    return str(uuid.uuid4()).upper()


def probe_duration_us(media_path: Path) -> int:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(media_path)],
        text=True,
    ).strip()
    return round(float(out) * US)


def main() -> int:
    if subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower().count("capcut.exe"):
        print("CapCut.exe is running: close CapCut Desktop first.", file=sys.stderr)
        return 1
    if not TEMPLATE.is_dir():
        print(f"Template draft not found: {TEMPLATE}", file=sys.stderr)
        return 1
    if DST.exists():
        if "--replace" not in sys.argv:
            print(f"{DST} already exists; pass --replace to rebuild it.", file=sys.stderr)
            return 1
        shutil.rmtree(DST)

    T = json.loads((TEMPLATE / "draft_content.json").read_text(encoding="utf-8"))
    index = {}
    for k, lst in T["materials"].items():
        if isinstance(lst, list):
            for x in lst:
                if isinstance(x, dict) and "id" in x:
                    index[x["id"]] = (k, x)

    tpl_transitions = {}
    for tr in T["materials"].get("transitions", []):
        if tr.get("name") and tr["name"] not in tpl_transitions and Path(tr.get("path", "")).exists():
            tpl_transitions[tr["name"]] = tr

    tpl_track = {t["type"]: t for t in T["tracks"]}
    tpl_seg = {k: tpl_track[k]["segments"][0] for k in ("video", "audio", "text")}

    D = copy.deepcopy(T)
    for k, lst in D["materials"].items():
        if isinstance(lst, list):
            lst.clear()
    D["tracks"] = []
    D["relationships"] = []
    D["id"] = nid()
    D["name"] = ""
    D["fps"] = 60.0
    D["canvas_config"] = {"ratio": "custom", "width": 1080, "height": 1920, "background": None}

    def clone(kind: str, start_us: int, dur_us: int, src_start_us: int = 0, **mat_over):
        seg = copy.deepcopy(tpl_seg[kind])
        seg["id"] = nid()
        lst, mat = index[seg["material_id"]]
        mat = copy.deepcopy(mat)
        mat["id"] = nid()
        mat.update(mat_over)
        D["materials"][lst].append(mat)
        seg["material_id"] = mat["id"]
        refs = []
        for r in seg.get("extra_material_refs", []):
            rl, rm = index[r]
            if rl == "transitions":
                continue  # attach transitions explicitly per shot boundary
            rm = copy.deepcopy(rm)
            rm["id"] = nid()
            D["materials"][rl].append(rm)
            refs.append(rm["id"])
        seg["extra_material_refs"] = refs
        seg["target_timerange"] = {"start": start_us, "duration": dur_us}
        if seg.get("source_timerange") is not None:
            seg["source_timerange"] = {"start": src_start_us, "duration": dur_us}
        return seg, mat

    def add_track(kind: str, segs: list):
        t = copy.deepcopy(tpl_track[kind])
        t["id"] = nid()
        t["segments"] = segs
        D["tracks"].append(t)

    # ---- Video track: 21 edit-length 60 fps clips + boundary transitions
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    vsegs, meta_media, t_us, now = [], [], 0, int(time.time())
    applied_transitions = []
    for s in plan["shots"]:
        sid = s["id"]
        clip = EDIT_DIR / f"{sid}.mp4"
        if not clip.is_file():
            raise FileNotFoundError(f"Missing clip: {clip}")
        frames_60 = (int(s["end_frame"]) - int(s["start_frame"]) + 1) * 2
        dur = round(frames_60 * US / 60)
        seg, _ = clone(
            "video",
            t_us,
            dur,
            path=clip.as_posix(),
            material_name=clip.name,
            duration=dur,
            width=1080,
            height=1920,
            has_audio=False,
            unique_id=uuid.uuid4().hex,
            local_material_id=str(uuid.uuid4()),
        )
        seg["volume"] = 1.0
        tr_name = SHOT_TRANSITIONS.get(sid)
        if tr_name and tr_name in tpl_transitions:
            tr = copy.deepcopy(tpl_transitions[tr_name])
            tr["id"] = nid()
            tr["duration"] = 500_000
            D["materials"]["transitions"].append(tr)
            seg["extra_material_refs"].insert(2, tr["id"])
            applied_transitions.append((sid, tr_name))
        vsegs.append(seg)
        t_us += dur
        meta_media.append(
            dict(
                ai_group_type="",
                create_time=now,
                duration=dur,
                enter_from=0,
                extra_info=clip.name,
                file_Path=clip.as_posix(),
                height=1920,
                id=str(uuid.uuid4()),
                import_time=now,
                import_time_ms=now * 1_000_000,
                item_source=1,
                material_color_tag="",
                md5="",
                metetype="video",
                roughcut_time_range={"duration": dur, "start": 0},
                sub_time_range={"duration": -1, "start": -1},
                type=0,
                width=1080,
            )
        )
    TOTAL = t_us
    add_track("video", vsegs)

    # ---- Audio tracks: VO + SFX Scene + SFX Transition + BGM
    audio_items = [("VO", VO, 1.0)]
    if SFX_SCENE.is_file():
        audio_items.append(("SFX_Scene", SFX_SCENE, 1.0))
    if SFX_TRANS.is_file():
        audio_items.append(("SFX_Transition", SFX_TRANS, 1.0))
    if BGM.is_file():
        audio_items.append(("BGM_CalmAmbient", BGM, 0.45))

    vo_dur = 0
    for label, apath, vol in audio_items:
        adur = probe_duration_us(apath)
        if label == "VO":
            vo_dur = adur
        aseg, _ = clone(
            "audio",
            0,
            min(adur, TOTAL),
            path=apath.as_posix(),
            name=apath.name,
            duration=adur,
            music_id=str(uuid.uuid4()),
            local_material_id=str(uuid.uuid4()),
            unique_id=uuid.uuid4().hex,
        )
        aseg["volume"] = vol
        add_track("audio", [aseg])
        meta_media.append(
            dict(
                ai_group_type="",
                create_time=now,
                duration=adur,
                enter_from=0,
                extra_info=apath.name,
                file_Path=apath.as_posix(),
                height=0,
                id=str(uuid.uuid4()),
                import_time=now,
                import_time_ms=now * 1_000_000,
                item_source=1,
                material_color_tag="",
                md5="",
                metetype="music",
                roughcut_time_range={"duration": adur, "start": 0},
                sub_time_range={"duration": -1, "start": -1},
                type=0,
                width=0,
            )
        )

    # ---- Text track: 150 word-by-word captions
    words = json.loads(WORDS_JSON.read_text(encoding="utf-8"))["words"]
    tsegs = []
    for i, w in enumerate(words):
        st = round(float(w["start"]) * US)
        en = round(
            (words[i + 1]["start"] if i + 1 < len(words) and words[i + 1]["start"] - w["end"] < 0.35 else w["end"]) * US
        )
        nxt = round(float(words[i + 1]["start"]) * US) if i + 1 < len(words) else TOTAL
        en = min(max(en, st + 120_000), nxt, TOTAL)
        if en <= st:
            continue
        seg, mat = clone("text", st, en - st)
        c = json.loads(mat["content"])
        c["text"] = w["text"]
        for sty in c.get("styles", []):
            sty["range"] = [0, len(w["text"])]
        mat["content"] = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
        tsegs.append(seg)
    add_track("text", tsegs)
    D["duration"] = TOTAL

    # ---- Write CapCut draft folder
    tpl_tl = json.loads((TEMPLATE / "timeline_layout.json").read_text(encoding="utf-8"))["dockItems"][0]["timelineIds"][0]
    skip = shutil.ignore_patterns("draft_content.json*", "draft_cover.jpg", "draft_meta_info.json", "Timelines", "template-*.tmp")
    shutil.copytree(TEMPLATE, DST, ignore=skip)
    shutil.copytree(
        TEMPLATE / "Timelines" / tpl_tl,
        DST / "Timelines" / D["id"],
        ignore=shutil.ignore_patterns("draft_content.json*", "draft_cover.jpg", "template*.tmp"),
    )
    body = json.dumps(D, ensure_ascii=False, separators=(",", ":"))
    for p in (DST / "draft_content.json", DST / "Timelines" / D["id"] / "draft_content.json"):
        p.write_text(body, encoding="utf-8")
    for f in ("draft_agency_config.json", "draft.extra"):
        shutil.copy2(TEMPLATE / f, DST / f)
    (DST / "draft_biz_config.json").write_text("", encoding="utf-8")
    (DST / "key_value.json").write_text("{}", encoding="utf-8")
    (DST / "draft_virtual_store.json").write_text(json.dumps({"draft_materials": [], "draft_virtual_store": []}), encoding="utf-8")
    (DST / "timeline_layout.json").write_text(
        json.dumps({"dockItems": [{"dockIndex": 0, "ratio": 1, "timelineIds": [D["id"]], "timelineNames": ["Timeline 01"]}], "layoutOrientation": 1}),
        encoding="utf-8",
    )
    (DST / "draft_settings").write_text(
        f"[General]\ncustom_ratio_height=1920\ncustom_ratio_width=1080\ndraft_create_time={now}\ndraft_last_edit_time={now}\nreal_edit_seconds=0\nreal_edit_keys=0\n",
        encoding="utf-8",
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", str(EDIT_DIR / "SHOT_01.mp4"), "-frames:v", "1", "-vf", "scale=360:640", str(DST / "draft_cover.jpg")],
        check=True,
    )
    shutil.copy2(DST / "draft_cover.jpg", DST / "Timelines" / D["id"] / "draft_cover.jpg")

    meta = json.loads((TEMPLATE / "draft_meta_info.json").read_text(encoding="utf-8"))
    draft_id = nid()
    meta.update(
        draft_fold_path=DST.as_posix(),
        draft_id=draft_id,
        draft_name=NAME,
        tm_duration=TOTAL,
        tm_draft_create=now * 1_000_000,
        tm_draft_modified=now * 1_000_000,
        draft_cover="draft_cover.jpg",
        draft_materials=[{"type": 0, "value": meta_media}],
        draft_segment_extra_info=[],
        draft_materials_copied_info=[],
    )
    (DST / "draft_meta_info.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    # ---- Register in CapCut project list (backup first)
    rp = CAPCUT_ROOT / "root_meta_info.json"
    backup = POST / f"root_meta_info.backup_{now}.json"
    shutil.copy2(rp, backup)
    root = json.loads(rp.read_text(encoding="utf-8"))
    entry = copy.deepcopy(next(e for e in root["all_draft_store"] if e["draft_name"] == TEMPLATE_NAME))
    entry.update(
        draft_name=NAME,
        draft_fold_path=DST.as_posix(),
        draft_id=draft_id,
        tm_duration=TOTAL,
        draft_cover=DST.as_posix() + "\\draft_cover.jpg",
        tm_draft_create=now * 1_000_000,
        tm_draft_modified=now * 1_000_000,
    )
    entry["draft_json_file"] = DST.as_posix() + "\\draft_content.json"
    existing = [e for e in root["all_draft_store"] if e["draft_name"] == NAME]
    root["all_draft_store"] = [e for e in root["all_draft_store"] if e["draft_name"] != NAME]
    root["all_draft_store"].insert(0, entry)
    if isinstance(root.get("draft_ids"), int) and not existing:
        root["draft_ids"] += 1
    rp.write_text(json.dumps(root, ensure_ascii=False), encoding="utf-8")

    report = {
        "project": str(DST),
        "draft_id": draft_id,
        "duration_us": TOTAL,
        "duration_s": round(TOTAL / US, 3),
        "video_segments": len(vsegs),
        "transitions": applied_transitions,
        "audio_tracks": [label for label, _, _ in audio_items],
        "captions": len(tsegs),
        "vo_us": vo_dur,
        "backup_root_meta": str(backup),
    }
    (POST / "capcut_draft_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("CAPCUT_DRAFT_READY", DST, "segments", len(vsegs), "transitions", len(applied_transitions), "audio", len(audio_items), "captions", len(tsegs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
