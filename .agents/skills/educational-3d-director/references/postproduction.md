# FFmpeg + Editor Video postproduction

Binding rules: **editor-video.md** (handoff files, load command, revisions) and **eevee-shot-render.md**. Render clean shots individually with Eevee, encode each one, then load shots, VO, word-by-word subtitles, SFX and BGM into Editor Video with `tools/post/masuk_editor.py`. Word timing must come from approved audio alignment. `scripts/build_postproduction.py` can still generate cue sheets for planning.

Blender and FFmpeg never create the assembled movie.
