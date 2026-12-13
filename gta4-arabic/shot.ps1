# Test helper: press keys in the GTA IV window (optional) and save a picture of it.
# A picture is saved only while the game is the window in front.
# Usage: .\shot.ps1 -Out out\shot1.png -Wait 10        (only a picture: click the game during the wait)
#        .\shot.ps1 -Keys ESC,DOWN,ENTER -Out out\shot2.png
#        .\shot.ps1 -Start                              (start the game in a window through Steam first)
param([string[]]$Keys = @(), [string]$Out = "$PSScriptRoot\out\shot.png", [switch]$Start, [int]$Wait = 2)
$game = 'C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto IV\GTAIV'
Add-Type -AssemblyName System.Drawing
if (-not ('Win32Gta' -as [type])) {
    Add-Type @'
using System; using System.Runtime.InteropServices;
public struct RECT { public int L, T, R, B; }
public static class Win32Gta {
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint type);
}
'@
}
[Win32Gta]::SetProcessDPIAware() | Out-Null   # else the window position is wrong on a scaled 4K screen
if ($Start) {
    # commandline.txt is read by the game at start; -windowed lets us take pictures of it
    $cmd = "$game\commandline.txt"; $ours = "-windowed -width 1280 -height 720"
    if ((Test-Path $cmd) -and [IO.File]::ReadAllText($cmd) -ne $ours) { Copy-Item $cmd "$cmd.bak" -Force }   # the user's own options
    [IO.File]::WriteAllText($cmd, $ours)
    Start-Process 'steam://rungameid/12210'
    "started through Steam"
    return
}
$p = Get-Process GTAIV, PlayGTAIV -ErrorAction SilentlyContinue | Sort-Object Name | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { "GTAIV window not found. Running: $((Get-Process | Where-Object { $_.Name -match 'GTA|Launcher|SocialClub|PlayGTA' } | ForEach-Object { $_.Name + '[' + $_.MainWindowTitle + ']' }) -join ', ')"; return }
$vk = @{ ESC = 0x1B; ENTER = 0x0D; UP = 0x26; DOWN = 0x28; LEFT = 0x25; RIGHT = 0x27; SPACE = 0x20; BACK = 0x08; P = 0x50 }
if ($Keys.Count) {
    # Windows only lets a program bring a window to the front right after a key press: tap Alt first
    [Win32Gta]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero)
    $front = [Win32Gta]::SetForegroundWindow($p.MainWindowHandle)
    [Win32Gta]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
    if (-not $front) { "could not bring the game window to the front; no keys sent"; return }
    Start-Sleep -Milliseconds 1200
    foreach ($k in $Keys) {
        $code = [byte]$vk[$k]; $scan = [byte][Win32Gta]::MapVirtualKey($code, 0)
        $ext = if ($k -in 'UP', 'DOWN', 'LEFT', 'RIGHT') { 1 } else { 0 }   # arrow keys are "extended" keys
        # ENTER and ESC are proven to work this way; arrow keys have never reached the game
        [Win32Gta]::keybd_event($code, $scan, $ext, [UIntPtr]::Zero)
        Start-Sleep -Milliseconds 120
        [Win32Gta]::keybd_event($code, $scan, ($ext -bor 2), [UIntPtr]::Zero)
        Start-Sleep -Milliseconds 600
    }
}
Start-Sleep $Wait
# a window on top of the game (a chat, say) would end up in the picture
if ([Win32Gta]::GetForegroundWindow() -ne $p.MainWindowHandle) { "the game is not the front window; no picture saved"; return }
$r = New-Object RECT; [Win32Gta]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
$w = $r.R - $r.L; $h = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $h
[System.Drawing.Graphics]::FromImage($bmp).CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
$bmp.Save($Out)
"saved $Out ($w x $h) title '$($p.MainWindowTitle)'"
