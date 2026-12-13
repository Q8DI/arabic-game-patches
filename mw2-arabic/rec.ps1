# Record the Modern Warfare 2 window (no sound: no loopback device on this PC). ASCII only.
#   powershell -File rec.ps1 start    -> starts ffmpeg in the background, prints the file name
#   powershell -File rec.ps1 stop     -> stops it (the .mkv stays playable) and remuxes to .mp4
param([string]$Action = 'start')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dir = Join-Path $here 'out\rec'
New-Item -ItemType Directory -Force $dir | Out-Null
$ff = (Get-Command ffmpeg).Source
$flag = Join-Path $dir 'current.txt'
if ($Action -eq 'start') {
    $name = 'mw2_play_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
    $mkv = Join-Path $dir ($name + '.mkv')
    $args = "-hide_banner -loglevel warning -y -f gdigrab -framerate 30 -offset_x 2 -offset_y 15 -video_size 1720x996 -t 3600 -i desktop -c:v h264_nvenc -preset p4 -rc vbr -cq 23 -b:v 0 -pix_fmt yuv420p `"$mkv`""
    $p = Start-Process -FilePath $ff -ArgumentList $args -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $dir 'ffmpeg.log')
    Set-Content -Path $flag -Value "$($p.Id)|$mkv" -Encoding ascii
    "recording pid $($p.Id) -> $mkv"
} else {
    $pid2, $mkv = (Get-Content $flag -Encoding ascii).Split('|')
    Stop-Process -Id ([int]$pid2) -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
    $mp4 = [IO.Path]::ChangeExtension($mkv, '.mp4')
    & $ff -hide_banner -loglevel error -y -i $mkv -c copy $mp4
    "saved $mp4 ($([math]::Round((Get-Item $mp4).Length / 1MB, 1)) MB)"
}
