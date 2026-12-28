# CapCut — import order (18 separate shots + VO)

The CapCut project `202611121436` currently holds three stacked copies of the FFmpeg-assembled video, which has burnt-in subtitles. Delete those first. Then build the timeline from these clips **in this order**, back to back with no gaps, on one video track:

| # | Clip | Start (s) | Length (s) | Note |
|---|---|---|---|---|
| 01 | `renders/shot_01.mp4` | 0.000 | 2.367 |  |
| 02 | `renders/shot_02.mp4` | 2.367 | 4.867 |  |
| 03 | `renders/shot_03_v2.mp4` | 7.233 | 3.300 | **v2 repair** |
| 04 | `renders/shot_04.mp4` | 10.533 | 2.233 |  |
| 05 | `renders/shot_05.mp4` | 12.767 | 4.533 |  |
| 06 | `renders/shot_06.mp4` | 17.300 | 3.833 |  |
| 07 | `renders/shot_07.mp4` | 21.133 | 5.233 |  |
| 08 | `renders/shot_08.mp4` | 26.367 | 4.900 |  |
| 09 | `renders/shot_09_v2.mp4` | 31.267 | 4.033 | **v2 repair** |
| 10 | `renders/shot_10.mp4` | 35.300 | 3.533 |  |
| 11 | `renders/shot_11_v2.mp4` | 38.833 | 2.467 | **v2 repair** |
| 12 | `renders/shot_12.mp4` | 41.300 | 4.300 |  |
| 13 | `renders/shot_13_v2.mp4` | 45.600 | 2.467 | **v2 repair** |
| 14 | `renders/shot_14.mp4` | 48.067 | 4.600 |  |
| 15 | `renders/shot_15_v2.mp4` | 52.667 | 3.733 | **v2 repair** |
| 16 | `renders/shot_16.mp4` | 56.400 | 4.200 |  |
| 17 | `renders/shot_17.mp4` | 60.600 | 3.033 |  |
| 18 | `renders/shot_18_v2.mp4` | 63.633 | 5.267 | **v2 repair** |

Total: 2067 frames = 68.9 s, matching the VO length.

Audio: `audio/voice_over.mp3` on its own audio track, starting at 0:00.
Subtitles: import `postproduction/word_captions_audio.srt` for word-by-word captions, or `captions_audio.srt` for one caption per line. Both are timed from the VO itself. Check the flagged words listed in `VO_TIMING_REPORT.md` by ear.
Do not use: `renders/final_iphone_crash_detection.mp4` (assembled outside CapCut, with burnt-in subtitles), `word_captions.srt` or `captions.srt` (timings not taken from the audio), or the old clips that have a `_v2` replacement.
Scene SFX and transitions: `editorial_cues.csv`, plus the per-shot notes in the `CAPCUT_HANDOFF_SHOT_*_V2.md` files.

After editing, export from CapCut at 1080x1920, H.264, 30 fps, with AAC audio.
