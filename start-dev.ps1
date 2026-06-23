$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "myproject"
$frontend = Join-Path $root "Vue"
$python = Join-Path $root "venv\Scripts\python.exe"

Write-Host "=== 启动 百万箱子 ===" -ForegroundColor Cyan
Write-Host ""

# ---- Check Python venv ----
if (-not (Test-Path $python)) {
    Write-Host "[*] 创建 Python 虚拟环境..." -ForegroundColor Yellow
    & "python" -m venv "$root\venv"
    if (-not (Test-Path $python)) {
        Write-Host "[!] 创建 Python 虚拟环境失败" -ForegroundColor Red
        pause
        exit 1
    }
}

# ---- Check npm dependencies ----
$vueCli = Join-Path $frontend "node_modules\@vue\cli-service\bin\vue-cli-service.js"
if (-not (Test-Path $vueCli)) {
    Write-Host "[*] 安装前端依赖 (npm install)..." -ForegroundColor Yellow
    Push-Location $frontend
    npm install
    Pop-Location
    if (-not (Test-Path $vueCli)) {
        Write-Host "[!] npm install 失败" -ForegroundColor Red
        pause
        exit 1
    }
}

# ---- Kill old processes on ports 8000 / 8080 ----
Write-Host "[*] 释放端口 8000 / 8080 ..." -ForegroundColor Yellow
foreach ($port in @(8000, 8080)) {
    try {
        $conn = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
        foreach ($c in $conn) {
            $pid = $c.OwningProcess
            if ($pid -and $pid -ne $PID) {
                Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                Write-Host "   已结束 PID $pid (端口 $port)" -ForegroundColor Gray
            }
        }
    } catch { }
}
Start-Sleep -Milliseconds 500

# ---- Start Django backend ----
Write-Host "[*] 启动后端 Django → http://127.0.0.1:8000" -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -WindowStyle Normal -ArgumentList "/k cd /d `"$backend`" && `"$python`" manage.py runserver 0.0.0.0:8000 --noreload"

# ---- Start Vue dev server ----
Write-Host "[*] 启动前端 Vue  → http://127.0.0.1:8080" -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -WindowStyle Normal -ArgumentList "/k cd /d `"$frontend`" && npx vue-cli-service serve --host 0.0.0.0 --port 8080"

Start-Sleep -Seconds 3
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  后端: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "  前端: http://127.0.0.1:8080" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "保持两个控制台窗口打开，不要关闭" -ForegroundColor Yellow
Write-Host "在浏览器中打开 http://127.0.0.1:8080 开始游戏" -ForegroundColor Yellow
Write-Host ""
pause
