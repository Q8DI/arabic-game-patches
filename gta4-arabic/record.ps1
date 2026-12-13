# Test helper: while you play, save a picture of the GTA IV window every few seconds into out\play\.
# A picture is taken ONLY while the game is the window in front, so nothing else on the screen is saved.
# It stops when the game closes (or after -Minutes) and removes the window-mode file shot.ps1 -Start made.
param([int]$Every = 4, [int]$Minutes = 15)
$game = 'C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto IV\GTAIV'
$dir = "$PSScriptRoot\out\play"
New-Item -ItemType Directory -Force $dir | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public struct RECT { public int L, T, R, B; }
public static class Win32Rec {
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
[Win32Rec]::SetProcessDPIAware() | Out-Null
$end = (Get-Date).AddMinutes($Minutes); $n = 0; $seen = $false
while ((Get-Date) -lt $end) {
    Start-Sleep $Every
    $all = @(Get-Process GTAIV, PlayGTAIV -ErrorAction SilentlyContinue)
    if (-not $all) { if ($seen) { break } else { continue } }
    $seen = $true
    $front = [Win32Rec]::GetForegroundWindow()
    if (-not ($all | Where-Object { $_.MainWindowHandle -eq $front -and $front -ne [IntPtr]::Zero })) { continue }
    $r = New-Object RECT; [Win32Rec]::GetWindowRect($front, [ref]$r) | Out-Null
    if ($r.R - $r.L -lt 200) { continue }
    $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $n++; $bmp.Save(('{0}\{1:d3}.png' -f $dir, $n)); $g.Dispose(); $bmp.Dispose()
}
$cmd = "$game\commandline.txt"
if ($seen -and -not (Get-Process GTAIV, PlayGTAIV -ErrorAction SilentlyContinue) -and (Test-Path $cmd) -and
    [IO.File]::ReadAllText($cmd) -eq "-windowed -width 1280 -height 720") {   # exactly what shot.ps1 -Start writes
    Remove-Item $cmd -Confirm:$false
    if (Test-Path "$cmd.bak") { Move-Item "$cmd.bak" $cmd }
}
"recording ended: $n pictures in $dir; window-mode file left: $(Test-Path $cmd)"
