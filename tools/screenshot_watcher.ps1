# Polls tools\.shot. Its first line is a file name (without .png) or "stop".
# Each request is captured with capture_window.ps1 into docs\img\<name>.png
# and logged to tools\.shot.log.
$trigger = Join-Path $PSScriptRoot ".shot"
$log = Join-Path $PSScriptRoot ".shot.log"
Write-Output "Screenshot watcher is running. Leave this window open."
while ($true) {
    if (Test-Path $trigger) {
        $name = (Get-Content $trigger -Encoding UTF8 | Select-Object -First 1).Trim()
        Remove-Item $trigger
        if ($name -eq "stop") { "stopped" | Add-Content $log -Encoding UTF8; break }
        try {
            $result = & (Join-Path $PSScriptRoot "capture_window.ps1") -Out "docs\img\$name.png"
        } catch { $result = "ERROR $name : $_" }
        Write-Output $result
        $result | Add-Content $log -Encoding UTF8
    }
    Start-Sleep -Milliseconds 300
}
