# qingnang-app · 本地 → 手机 一键部署
# Build → Cap Sync → Gradle → ADB install
# 用法: cd e:\工作\qingnang-app\frontend; powershell -File ..\.trae\skills\qingnang-deploy\scripts\deploy-local.ps1

$ErrorActionPreference = 'Stop'
$ROOT = Split-Path $PSScriptRoot -Parent 2    # 跳到 e:\工作\qingnang-app
$FE   = "$ROOT\frontend"
$AND  = "$FE\android"
$APK  = "$AND\app\build\outputs\apk\debug\app-debug.apk"

Write-Host "=== 1/4  Build (app mode) ===" -ForegroundColor Cyan
Push-Location $FE
npm run build -- --mode app
if ($LASTEXITCODE -ne 0) { Pop-Location; exit 1 }
Pop-Location

Write-Host "=== 2/4  Cap Sync Android ===" -ForegroundColor Cyan
Push-Location $FE
.\node_modules\.bin\cap.cmd sync android
if ($LASTEXITCODE -ne 0) { Pop-Location; exit 1 }
Pop-Location

Write-Host "=== 3/4  Gradle assembleDebug ===" -ForegroundColor Cyan
Push-Location $AND
.\gradlew.bat assembleDebug --no-daemon
if ($LASTEXITCODE -ne 0) { Pop-Location; exit 1 }
Pop-Location

Write-Host "=== 4/4  ADB install ===" -ForegroundColor Cyan
$devices = (adb devices 2>&1 | Select-String "device$")
if (-not $devices) {
    Write-Host "⚠️  没有检测到设备 — 跳过 adb install" -ForegroundColor Yellow
    Write-Host "APK 已就绪: $APK" -ForegroundColor Green
} else {
    adb install -r $APK
    Write-Host "✅  App 已推送到手机" -ForegroundColor Green
    Write-Host "   启动验证: adb shell am start -n com.qingnang.app/.MainActivity" -ForegroundColor Gray
}

Write-Host "`n🎉 全部完成" -ForegroundColor Green
