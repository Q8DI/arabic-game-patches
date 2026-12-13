# Debug helper: put patched versions of only the given .ff files in the game (others original),
# start the game windowed, and print OK (main menu reached), CRASH (error console) or EXITED.
# Usage: .\try_files.ps1 ui.ff code_post_gfx.ff      (-NoCopy: leave the game files as they are)
param([string[]]$Files, [switch]$NoCopy)
$game = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty World at War'
$zone = "$game\zone\english"
$here = $PSScriptRoot
if (-not $NoCopy -and -not (Test-Path "$here\backup\*.ff")) { 'no backup\*.ff; nothing to test'; return }
Add-Type -AssemblyName System.Windows.Forms
$shell = New-Object -ComObject WScript.Shell

function Stop-Game {
    $p = Get-Process CoDWaW -ErrorAction SilentlyContinue
    if (-not $p) { return }
    $p.CloseMainWindow() | Out-Null          # polite quit first, so the next start has no safe-mode question
    if (-not $p.WaitForExit(8000)) { $p | Stop-Process -Force; Start-Sleep 2 }
}

Stop-Game
if (-not $NoCopy) { foreach ($b in Get-ChildItem "$here\backup\*.ff") {
    $src = if ($Files -contains $b.Name) { "$here\out\$($b.Name)" } else { $b.FullName }
    Copy-Item $src "$zone\$($b.Name)" -Force
} }
Start-Process -FilePath "$game\CoDWaW.exe" -WorkingDirectory $game -ArgumentList '+set r_fullscreen 0 +set r_mode 1280x720'
$result = 'EXITED'; $stable = 0; $gone = 0
for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep 1
    $p = Get-Process CoDWaW -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $p) { if (++$gone -ge 20) { break }; continue }   # the exe restarts itself through Steam; wait for it
    $gone = 0
    $t = $p.MainWindowTitle
    if ($t -like '*Console*') { $result = 'CRASH'; break }
    if ($t -like '*Safe Mode*' -or $t -like '*Optimal*' -or $t -like '*Recommended*') {
        if ($shell.AppActivate($t)) { Start-Sleep -Milliseconds 300; [System.Windows.Forms.SendKeys]::SendWait('%n') }
        $stable = 0; continue
    }
    if ($t -match '^Call of Duty\W?$') { $stable++ } else { $stable = 0 }  # no (R) sign here: PS 5.1 misreads it
    if ($stable -ge 20) { $result = 'OK'; break }
}
if ($result -eq 'OK') {  # title alone is not enough: a stuck load shows a black window. Measure brightness.
    Start-Sleep 10
    Add-Type -AssemblyName System.Drawing
    if (-not ('Win32Rect' -as [type])) {
        Add-Type @'
using System; using System.Runtime.InteropServices;
public struct RECT { public int L, T, R, B; }
public static class Win32Rect { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r); }
'@
    }
    $p = Get-Process CoDWaW | Select-Object -First 1
    $r = New-Object RECT; [Win32Rect]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
    $w = $r.R - $r.L; $h = $r.B - $r.T
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    [System.Drawing.Graphics]::FromImage($bmp).CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $sum = 0; $n = 0
    for ($x = 20; $x -lt $w - 20; $x += 23) { for ($y = 60; $y -lt $h - 20; $y += 23) { $c = $bmp.GetPixel($x, $y); $sum += $c.R + $c.G + $c.B; $n++ } }
    $bright = [int]($sum / [Math]::Max($n, 1) / 3)
    if ($bright -lt 8) { $result = 'BLACK' }
    $result += " (brightness $bright)"
}
"$result : $($Files -join ', ')"
if ($result -eq 'CRASH') { Get-Process CoDWaW -ErrorAction SilentlyContinue | Stop-Process -Force }
