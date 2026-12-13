# Report the state of the iw4sp window; with -Restore bring it to the front (no key or mouse input is sent).
param([switch]$Restore)
Add-Type -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
public struct RECT { public int L, T, R, B; }
'@ -Name N -Namespace U
$p = Get-Process iw4sp -ErrorAction SilentlyContinue
if (-not $p) { 'iw4sp is not running'; exit }
$h = $p.MainWindowHandle
$r = New-Object U.N+RECT
[U.N]::GetWindowRect($h, [ref]$r) | Out-Null
"pid $($p.Id) handle $h title '$($p.MainWindowTitle)' iconic $([U.N]::IsIconic($h)) visible $([U.N]::IsWindowVisible($h)) rect $($r.L),$($r.T),$($r.R),$($r.B) responding $($p.Responding)"
if ($Restore) { [U.N]::ShowWindow($h, 9) | Out-Null; [U.N]::SetForegroundWindow($h) | Out-Null; 'restored' }
