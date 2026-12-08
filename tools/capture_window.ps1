# Save a PNG of the browser window whose title contains a given text.
# Usage: powershell -ExecutionPolicy Bypass -File tools\capture_window.ps1 -Out docs\img\ui-main.png
param(
    [Parameter(Mandatory = $true)][string]$Out,
    [string]$Title = "Поток",
    [int]$Delay = 1
)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Win {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int attr, out RECT r, int size);
}
"@
[Win]::SetProcessDPIAware() | Out-Null
$window = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like "*$Title*" } | Select-Object -First 1
if (-not $window) { throw "No window with '$Title' in its title." }
[Win]::ShowWindow($window.MainWindowHandle, 9) | Out-Null
[Win]::SetForegroundWindow($window.MainWindowHandle) | Out-Null
Start-Sleep -Seconds $Delay
$r = New-Object Win+RECT
# DWMWA_EXTENDED_FRAME_BOUNDS = 9: the visible frame without the invisible resize border.
[Win]::DwmGetWindowAttribute($window.MainWindowHandle, 9, [ref]$r, 16) | Out-Null
$w = $r.Right - $r.Left; $h = $r.Bottom - $r.Top
$bitmap = New-Object System.Drawing.Bitmap $w, $h
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($r.Left, $r.Top, 0, 0, $bitmap.Size)
$path = [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Out))
New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
$bitmap.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose(); $bitmap.Dispose()
Write-Output "Saved $path ($w x $h)"
