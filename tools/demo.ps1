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

function Invoke-Cli([string[]]$cliArgs, [string]$outFile) {
  Remove-Item $outFile -ErrorAction SilentlyContinue
  Start-Process $exe -ArgumentList $cliArgs -Wait -NoNewWindow -RedirectStandardOutput $outFile
  if (Test-Path $outFile) {
    $raw = Get-Content $outFile -Raw
    if ($raw -and $raw.Trim().Length -gt 0) {
      try { return ($raw | ConvertFrom-Json) } catch { return $null }
    }
  }
  return $null
}

function Get-ProjectSession {
  $j = Invoke-Cli @("open","--path",$proj,"--headless","true") "$out\open.json"
  if ($j -and $j.ok -and $j.value.sessionId) { return @{ id = $j.value.sessionId; owned = $true } }
  # 兜底：复用已打开的会话（EDA GUI 已开着时单实例会顶掉 open）
  $sj = Invoke-Cli @("session","list") "$out\sessions.json"
  if ($sj -and $sj.value) {
    $hit = $sj.value | Where-Object { $_.status -eq "alive" -and "$($_.path)" -like "*BS-Test-01*" } | Select-Object -First 1
    if (-not $hit) { $hit = $sj.value | Where-Object { $_.status -eq "alive" } | Select-Object -First 1 }
    if ($hit) { return @{ id = $hit.sessionId; owned = $false } }
  }
  return $null
}

Write-Host ""
Write-Host "====  Board Sentinel Demo  ====" -ForegroundColor Yellow
Write-Host "[1/4] Opening project ..." -ForegroundColor Cyan
$sess = $null
for ($i = 0; $i -lt 3 -and -not $sess; $i++) {
  $sess = Get-ProjectSession
  if (-not $sess) { Start-Sleep 3 }
}
if (-not $sess) {
  Write-Host "ERROR: cannot open project. Please close EDA window and run again." -ForegroundColor Red
  exit 1
}
$sid = $sess.id
Start-Sleep 15
Write-Host "[2/4] Exporting project data (BOM / netlist / pads / silk / DRC) ..." -ForegroundColor Cyan
$dump = Invoke-Cli @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\dump.js","--timeout","180000") "$out\dump.json"
if (-not $dump -or -not $dump.ok) {
  Write-Host "ERROR: dump failed. Close EDA and retry." -ForegroundColor Red
  exit 1
}
if ($sess.owned) {
  Invoke-Cli @("session","close","--session",$sid,"--destroy") "$out\close.json" | Out-Null
} else {
  Write-Host "      (reusing the editor window already open; it will stay open)" -ForegroundColor DarkGray
}
Copy-Item "$out\dump.json" "$out\dump_last.json" -Force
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
$vis = Get-Process lceda-pro -ErrorAction SilentlyContinue | Where-Object { $_.SessionId -ne 0 }
if (-not $vis) {
  Start-Process $exe -ArgumentList @("stop") -Wait -NoNewWindow -RedirectStandardOutput "$out\stop.json" -ErrorAction SilentlyContinue
  Start-Sleep 1
  Get-Process lceda-pro -ErrorAction SilentlyContinue | Where-Object { $_.SessionId -eq 0 } | Stop-Process -Force -ErrorAction SilentlyContinue
}
Write-Host "DONE." -ForegroundColor Green
