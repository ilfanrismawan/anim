#!/usr/bin/env bash
# bash scripts/run_char.sh kunti|sundel|mie|wowo|pns|kipas|risoles|ramen|guling|badai [nama view ...]  : cat tekstur -> bangun -> render QA -> contact sheet
set -e; shopt -s nullglob; cd "$(dirname "$0")/.."; BL="$(ls -d /c/Program\ Files/Blender\ Foundation/Blender*/blender.exe | tail -1)"
case "$1" in
 kunti) P=paint_kunti_textures B=build_kunti_baddie D=kunti_baddie F=CHR_Kunti_Baddie;;
 sundel) P=paint_sundel_textures B=build_sundel_baddie D=sundel_baddie F=CHR_Sundel_Baddie;;
 mie) P=paint_mie_textures B=build_mie_ayam D=mie_ayam_tokoh F=CHR_MieAyam;;
 wowo) P= B=build_pak_wowo D=pak_wowo F=CHR_PakWowo;;
 pns) P=paint_pns_textures B=build_pns_streamer D=pns_streamer F=CHR_PNS_Streamer;;
 kipas) P=paint_kipas_textures B=build_kipas D=kipas F=CHR_Kipas;;
 risoles) P=paint_risoles_textures B=build_risoles D=risoles F=CHR_Risoles;;
 ramen) P=paint_ramen_textures B=build_ramen D=ramen F=CHR_Ramen;;
 guling) P=paint_guling_textures B=build_guling D=guling F=CHR_Guling;;
 badai) P=paint_badai_textures B=build_badai D=badai F=CHR_Badai;;
 *) echo "pilih kunti, sundel, mie, wowo, pns, kipas, risoles, ramen, guling, atau badai"; exit 1;;
esac; shift
[ -z "$P" ] || python scripts/$P.py
"$BL" -b --factory-startup --python-exit-code 1 -P scripts/$B.py 2>&1 | grep -E "Error|line |BUILT"
"$BL" -b assets/$D/$F.blend --python-exit-code 1 -P scripts/render_char_qa.py -- "$@" 2>&1 | grep -E "Error|line " || true
cd qa/$D; a=(0[1-5]_*.png); b=(0[6-9]_*.png 10_*.png)
ffmpeg -v error -y $(printf -- '-i %s ' "${a[@]}") -filter_complex "hstack=inputs=${#a[@]},scale=2400:-1" -update 1 sheet_turnaround.png
ffmpeg -v error -y $(printf -- '-i %s ' "${b[@]}") -filter_complex "hstack=inputs=${#b[@]},scale=2400:-1" -update 1 sheet_detail.png
