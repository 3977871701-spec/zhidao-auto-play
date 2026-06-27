Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WF {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int h2, bool r);
}
"@
$p = Get-Process python | Select-Object -First 1
if ($p) {
    $h = $p.MainWindowHandle
    if ($h -ne [IntPtr]::Zero) {
        [WF]::MoveWindow($h, 650, 100, 650, 680, $true)
        [WF]::ShowWindow($h, 9)
        [WF]::SetForegroundWindow($h)
        Write-Host "窗口已移动并激活!"
    } else {
        Write-Host "窗口句柄为空"
    }
}
