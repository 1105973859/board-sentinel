param([switch]$Compare)
$ErrorActionPreference = "Stop"
$exe  = "E:\lceda-pro\lceda-pro.exe"
$proj = "C:\Users\11059\Documents\LCEDA-Pro\projects\BS-Test-01.eprj2"
$root = "C:\Users\11059\board-sentinel"
$out  = "$root\demo-out"
$py = "C:\Users\11059\python312\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
New-Item -ItemType Directory -Force -Path $out | Out-Null
Set-Location $root
if (Test-Path "C:\Users\11059\bs_llm_key.txt") {
  $env:BS_LLM_API_KEY = (Get-Content "C:\Users\11059\bs_llm_key.txt" -Raw).Trim()
}
Write-Host ""
Write-Host "=== Board Sentinel 演示 ===" -ForegroundColor Yellow
Write-Host "[1/4] 打开工程..." -ForegroundColor Cyan
Start-Process $exe -ArgumentList @("open","--path",$proj,"--headless","true") -Wait -NoNewWindow -RedirectStandardOutput "$out\open.json"
$sid = (Get-Content "$out\open.json" -Raw | ConvertFrom-Json).value.sessionId
Start-Sleep 15
Write-Host "[2/4] 导出工程数据（BOM/网表/焊盘/丝印/DRC）..." -ForegroundColor Cyan
Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\dump.js","--timeout","180000") -Wait -NoNewWindow -RedirectStandardOutput "$out\dump.json"
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$out\close.json"
Write-Host "[3/4] 四层审查 + 模型解读..." -ForegroundColor Cyan
if ($Compare) {
  & $py bs.py --from-dump "$out\dump.json" --dump-dir "$out\after" --out "$out\report_after.html"
  Write-Host "[4/4] 生成复检对比..." -ForegroundColor Cyan
  & $py bs.py --compare "$out\before" "$out\after" --diff-out "$out\diff.md"
  Start-Process "$out\diff.md"
} else {
  & $py bs.py --from-dump "$out\dump.json" --dump-dir "$out\before" --out "$out\report.html"
  Write-Host "[4/4] 打开报告..." -ForegroundColor Cyan
  Start-Process "$out\report.html"
}
Write-Host "完成。" -ForegroundColor Green
