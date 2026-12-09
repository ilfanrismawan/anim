#!/usr/bin/env bash
# usage: scripts/polish_sweeps.sh before|after   -> previews/polish_<x>/sweep__<asset>__<control>_<v>.png
set -e
B=$(sed 's/BLENDER=//' scripts/blender_path.txt); W=$(pwd -W)
SUF=""; [ "$1" = "after" ] && SUF="_v2"
O="$W/previews/polish_$1/sweeps"; mkdir -p "previews/polish_$1/sweeps"
run() { f=$1; cam=$2; ctl=$3; extra=$4; for v in 0 0.5 1; do "$B" -b assets/${f}${SUF}.blend --python scripts/render_preview.py -- "$O" $extra $ctl=$v cams=$cam tag=${ctl}_$v 2>&1 | grep -E "Error|Traceback" || true; done; }
run env_mountain Wide dusk ""
run space_set SatClose panel_deploy ""
run fx_concepts Message compress "icon_pin=1"
run fx_concepts BlockersLeft ray_tree ""
run relay_room OverOperator msg_on_screen ""
run phone_ui_sos Front connected "pointing_visible=1 sat_angle=0"
run phone_ui_sos Front progress "sent_visible=1"
