﻿# 青囊三服务一键启动 (Windows PowerShell)
# 用法: powershell -ExecutionPolicy Bypass -File start.ps1

$ErrorActionPreference = "Continue"

# 硬编码绝对路径（避免 $PSScriptRoot 在 BOM 编码下解析错位）
$BACKEND_DIR  = "e:\工作\qingnang-APP\backend"
$FRONTEND_DIR = "e:\工作\qingnang-APP\frontend"
$ENGINE_DIR   = "e:\工作\qingmeng-engine"

# Step 1: kill 旧进程
Write-Host ""
Write-Host "[1/5] Killing stale python/node processes..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | ForEach-Object {
    try { Stop-Process -Id $_.Id -Force -ErrorAction Stop } catch {}
}
Get-Process node -ErrorAction SilentlyContinue | ForEach-Object {
    try { Stop-Process -Id $_.Id -Force -ErrorAction Stop } catch {}
}
Start-Sleep -Milliseconds 800

# Step 2: PostgreSQL
Write-Host "[2/5] Checking PostgreSQL..." -ForegroundColor Yellow
try {
    $pg = Test-NetConnection -ComputerName localhost -Port 5432 -WarningAction SilentlyContinue
    if ($pg.TcpTestSucceeded) { Write-Host "  OK  PostgreSQL 5432" -ForegroundColor Green }
    else { Write-Host "  WARN  PostgreSQL 5432 not reachable" -ForegroundColor Red }
} catch { Write-Host "  WARN  PostgreSQL check failed" -ForegroundColor Red }

# Step 3: qingmeng-engine 8000
Write-Host "[3/5] Starting qingmeng-engine :8000..." -ForegroundColor Yellow
if (Test-Path $ENGINE_DIR) {
    Start-Process python -ArgumentList "-m","uvicorn","qingmeng_engine.inference.server:app","--host","0.0.0.0","--port","8000" `
        -WorkingDirectory $ENGINE_DIR -WindowStyle Hidden
    Write-Host "  OK  started" -ForegroundColor Green
} else { Write-Host "  FAIL  $ENGINE_DIR not found" -ForegroundColor Red }

# Step 4: 青囊后端 8767
Write-Host "[4/5] Starting qingnang backend :8767..." -ForegroundColor Yellow
if (Test-Path $BACKEND_DIR) {
    Start-Process python -ArgumentList "-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8767","--reload" `
        -WorkingDirectory $BACKEND_DIR -WindowStyle Hidden
    Write-Host "  OK  started" -ForegroundColor Green
} else { Write-Host "  FAIL  $BACKEND_DIR not found" -ForegroundColor Red }

# Step 5: 前端 Vite 5173
Write-Host "[5/5] Starting Vite dev server :5173..." -ForegroundColor Yellow
if (Test-Path $FRONTEND_DIR) {
    Start-Process npm -ArgumentList "run","dev" `
        -WorkingDirectory $FRONTEND_DIR -WindowStyle Hidden
    Write-Host "  OK  started" -ForegroundColor Green
} else { Write-Host "  FAIL  $FRONTEND_DIR not found" -ForegroundColor Red }

# 汇总
Start-Sleep -Seconds 5
Write-Host ""
Write-Host "---------------------------------------------------" -ForegroundColor Cyan
Write-Host "  qingmeng-engine   http://localhost:8000/docs" -ForegroundColor Green
Write-Host "  qingnang-backend  http://localhost:8767/docs" -ForegroundColor Green
Write-Host "  frontend          http://localhost:5173" -ForegroundColor Green
Write-Host "---------------------------------------------------" -ForegroundColor Cyan
Write-Host ""

netstat -ano | findstr ":8000 :8767 :5173"
