param([Parameter(Mandatory=$true)][ValidateRange(1,7)][int]$Shot,[switch]$Render)
$base='D:/Anim'
$blender='C:/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe'
$story=Get-Content "$base/reports/09_storyboard_timing.json" -Raw | ConvertFrom-Json
$description=$story.shots[$Shot-1]
if($Shot -eq 6){
 $ranges=@(@{first=1203;last=1259;samples=32;tag='shot06_pre_32'},@{first=1260;last=1289;samples=64;tag='shot06_open_64'},@{first=1290;last=1378;samples=32;tag='shot06_post_32'})
}else{$ranges=@(@{first=$description.start;last=$description.end;samples=32;tag=('shot{0:00}_32' -f $Shot)})}
foreach($range in $ranges){
 $arguments=@('--scene','scenes/10_final_animation_temporal_qa.blend','--runtime','10_temporal_qa_runtime','--shot',"$Shot",'--start',"$($range.first)",'--end',"$($range.last)",'--samples',"$($range.samples)",'--tag',"$($range.tag)",'--output-root','renders/temporal_qa_final','--final-shot')
 if($Render){$arguments+='--render'}
 & $blender -b --python-exit-code 1 --python "$base/scripts/10_render_qa_range.py" -- @arguments
 if($LASTEXITCODE -ne 0){throw "Render command failed for $($range.tag)"}
}
