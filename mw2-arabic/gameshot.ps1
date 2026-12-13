# Bring the iw4sp window to the front (no key or mouse input), check that the game really is on top at 5 points, then save ONLY its client area.
# Usage: powershell -File gameshot.ps1 <out.png>      exit 0 = saved, exit 1 = not safe, nothing saved
param([string]$Out)
Add-Type -AssemblyName System.Drawing
Add-Type -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint f);
[DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
[DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(POINT p);
[DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr h, uint f);
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
[DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool at);
[DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
public struct RECT { public int L, T, R, B; }
public struct POINT { public int X, Y; }
'@ -Name G -Namespace U
[U.G]::SetProcessDPIAware() | Out-Null
$p = Get-Process iw4sp -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { 'iw4sp is not running'; exit 1 }
$h = $p.MainWindowHandle
[U.G]::ShowWindow($h, 9) | Out-Null
$fg = [U.G]::GetForegroundWindow(); $dummy = 0
$t1 = [U.G]::GetWindowThreadProcessId($fg, [ref]$dummy); $t2 = [U.G]::GetCurrentThreadId()
[U.G]::AttachThreadInput($t2, $t1, $true) | Out-Null
[U.G]::SetWindowPos($h, [IntPtr](-1), 0, 0, 0, 0, 0x0003) | Out-Null   # HWND_TOPMOST, no move/size
[U.G]::BringWindowToTop($h) | Out-Null
[U.G]::SetForegroundWindow($h) | Out-Null
[U.G]::AttachThreadInput($t2, $t1, $false) | Out-Null
$ok = $false
for ($i = 0; $i -lt 20 -and -not $ok; $i++) {
    Start-Sleep -Milliseconds 500
    $r = New-Object U.G+RECT; [U.G]::GetClientRect($h, [ref]$r) | Out-Null
    $o = New-Object U.G+POINT; [U.G]::ClientToScreen($h, [ref]$o) | Out-Null
    $w = $r.R - $r.L; $hh = $r.B - $r.T
    if ($w -lt 200 -or $hh -lt 200) { continue }
    $pts = @(@(0.5, 0.5), @(0.1, 0.1), @(0.9, 0.1), @(0.1, 0.9), @(0.9, 0.9))
    $good = ([U.G]::GetForegroundWindow() -eq $h)
    foreach ($q in $pts) {
        $pt = New-Object U.G+POINT; $pt.X = $o.X + [int]($w * $q[0]); $pt.Y = $o.Y + [int]($hh * $q[1])
        $top = [U.G]::GetAncestor([U.G]::WindowFromPoint($pt), 2); $pid2 = 0
        [U.G]::GetWindowThreadProcessId($top, [ref]$pid2) | Out-Null
        if ($pid2 -ne $p.Id) { $good = $false }
    }
    $ok = $good
}
if (-not $ok) { [U.G]::SetWindowPos($h, [IntPtr](-2), 0, 0, 0, 0, 0x0003) | Out-Null; 'game is NOT on top at all 5 points: nothing saved'; exit 1 }
$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($o.X, $o.Y, 0, 0, (New-Object System.Drawing.Size $w, $hh))
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
[U.G]::SetWindowPos($h, [IntPtr](-2), 0, 0, 0, 0, 0x0003) | Out-Null   # HWND_NOTOPMOST again
"saved ${w}x${hh} client area"
