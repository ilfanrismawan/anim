# Render contact frames for every shot scene (preview quality), one Blender process per shot.
param([string]$Out = "previews/contact_v1", [int]$Pct = 30)
$B = "C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
$extra = @{ "S11" = @(43, 45, 70); "S14" = @(110, 220); "S19" = @(160); "S13" = @(190, 200); "S16" = @(170) }
Get-ChildItem scenes -Filter "shot_S*.blend" | Sort-Object Name | ForEach-Object {
    $sid = $_.BaseName.Replace("shot_", "")
    $x = @(); if ($extra.ContainsKey($sid)) { $x = $extra[$sid] }
    & $B -b $_.FullName -P scripts/render_contact_frames.py -- $Out $Pct @x 2>&1 | Select-String -Pattern "Error|Traceback|WROTE"
}
"ALL DONE"
