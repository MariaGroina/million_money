Write-Host "Stopping existing services..." -ForegroundColor Yellow
foreach ($port in @(8000, 8080)) {
    try {
        $conn = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
        foreach ($c in $conn) {
            $pid = $c.OwningProcess
            if ($pid) {
                Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                Write-Host "  Killed PID $pid on port $port"
            }
        }
    } catch { }
}
Start-Sleep -Seconds 2
Write-Host "Restarting..." -ForegroundColor Green
& ".\start-dev.ps1"
