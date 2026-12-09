# Word timing from the recorded VO

Source audio: `audio/voice_over.mp3`. It is 68.911 s long and identical (SHA-256) to `D:\i\voice over.mp3`.
Script: `script/voiceover_id_revisi.txt`. It is identical to `D:\i\scripts revisi.txt`.
Method: `scripts/align_vo_words.py`.
- faster-whisper `medium` (CPU, int8) transcribed the audio with per-word timestamps. The raw result is in `vo_words_asr.json`.
- The approved script words were then aligned to the recognised words.
- Timings come from the audio, not from dividing durations by word count.

## Output files (import into CapCut)

| File | Content |
|---|---|
| `word_captions_audio.srt` | One script word per cue (159 cues). Use this for word-by-word subtitles. |
| `captions_audio.srt` | One cue per script line (18 cues) |
| `vo_word_timings.json` | Per word: start, end, source, needs_check |

Do not use `word_captions.srt` or `captions.srt`. Those older files were divided evenly per shot slot and do not follow the voice.

## Quality

- 144 of 159 script words matched a recognised word directly and use its measured start and end.
- 19 words are flagged `needs_check`:
  - 15 are words the model heard differently: shouted interjections and regional words.
  - 4 are matched words with low model confidence: "ipon" twice, "Ia", "satu".
- For the 15 differently-heard words, the time span comes from the audio segment the model assigned to that spot. Inside that span, the words are split by length.
- Every flagged span was checked against the audio energy. All contain speech, and none falls in silence.

Words to check by ear in CapCut (seconds):

| Word | Start–end |
|---|---|
| ipon / ieu | 0.00–0.86 |
| INNAMMAA SYUDUDUU!! | 3.70–5.48 |
| nyaho | 11.62–11.78 |
| Innammaaqolli innammaa qollaa, | 18.52–21.40 |
| hentakan. | 21.86–22.52 |
| Ia | 28.32–28.84 |
| DUARR MÉMÉKK!! | 32.32–33.64 (the model heard nothing here; the span is the gap between "ketiga," and "Merasakan") |
| ipon | 46.10–46.28 |
| satu | 50.10–50.44 |
| memberi tahu | 59.42–59.96 (spoken as one word) |
| teu | 61.76–61.94 |
| DAMNNN BRUHH!! | 67.72–68.86 |

## Shot cuts vs. measured speech

Most shot slots start 0.12–0.27 s before their line. That is a normal lead-in cut. Two slots do not match the narration listed in `edit_decisions.csv`:
- **SHOT_07** starts at 21.13 s. Its line ("Saat mobil berhenti …") starts at 22.86 s, so the first 1.7 s of SHOT_07 play under "merasakan hentakan".
- **SHOT_10** starts at 35.30 s. "merasakan tekanan udara" actually starts at 33.64 s, so it is heard over the end of SHOT_09 (the pressure sensor). This fits the picture.

Both are fine to keep. Adjust them in CapCut if you want the cut to land on the line.

## Note on the script

The script contains "MÉMÉKK", which is a crude word in Indonesian. The language gate for young viewers flags it, and platforms may flag it too. It is kept as recorded. Decide in CapCut whether to show it in subtitles.
