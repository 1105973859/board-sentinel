param([switch]$Compare)
$ErrorActionPreference = "Stop"
chcp 65001 | Out-Null
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$exe  = "E:\lceda-pro\lceda-pro.exe"
$proj = "C:\Users\11059\Documents\LCEDA-Pro\projects\BS-Test-01.eprj2"
$root = "C:\Users\11059\board-sentinel"
$out  = "$root\demo-out"
$py   = "C:\Users\11059\python312\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
New-Item -ItemType Directory -Force -Path $out | Out-Null
Set-Location $root
if (Test-Path "C:\Users\11059\bs_llm_key.txt") {
  $env:BS_LLM_API_KEY = (Get-Content "C:\Users\11059\bs_llm_key.txt" -Raw).Trim()
}
Write-Host ""
Write-Host "====  Board Sentinel Demo  ====" -ForegroundColor Yellow
Write-Host "[1/4] Opening project ..." -ForegroundColor Cyan
Start-Process $exe -ArgumentList @("open","--path",$proj,"--headless","true") -Wait -NoNewWindow -RedirectStandardOutput "$out\open.json"
$sid = (Get-Content "$out\open.json" -Raw | ConvertFrom-Json).value.sessionId
Start-Sleep 15
Write-Host "[2/4] Exporting project data (BOM / netlist / pads / silk / DRC) ..." -ForegroundColor Cyan
Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\dump.js","--timeout","180000") -Wait -NoNewWindow -RedirectStandardOutput "$out\dump.json"
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$out\close.json"
Write-Host "[3/4] Running review rules + AI explanation ..." -ForegroundColor Cyan
if ($Compare) {
  & $py bs.py --from-dump "$out\dump.json" --dump-dir "$out\after" --out "$out\report_after.html" --ascii
  Write-Host "[4/4] Building re-check diff ..." -ForegroundColor Cyan
  & $py bs.py --compare "$out\before" "$out\after" --diff-out "$out\diff.md"
  Start-Process notepad.exe "$out\diff.md"
  Start-Process "$out\report_after.html"
} else {
  & $py bs.py --from-dump "$out\dump.json" --dump-dir "$out\before" --out "$out\report.html" --ascii
  Write-Host "[4/4] Opening report ..." -ForegroundColor Cyan
  Start-Process "$out\report.html"
}
# 自愈：若无可见窗口（全部在 session 0），停掉后台服务，避免顶掉用户 GUI
$vis = Get-Process lceda-pro -ErrorAction SilentlyContinue | Where-Object { $_.SessionId -ne 0 }
if (-not $vis) {
  Start-Process $exe -ArgumentList @("stop") -Wait -NoNewWindow -RedirectStandardOutput "$out\stop.json" -ErrorAction SilentlyContinue
  Start-Sleep 1
  Get-Process lceda-pro -ErrorAction SilentlyContinue | Where-Object { $_.SessionId -eq 0 } | Stop-Process -Force -ErrorAction SilentlyContinue
}
Write-Host "DONE." -ForegroundColor Green
