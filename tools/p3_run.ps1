$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
# 清理残留 CLI 会话
Start-Process $exe -ArgumentList @("session","list") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\s_list.json"
$sl = Get-Content "$env:TEMP\s_list.json" -Raw | ConvertFrom-Json
foreach ($s in $sl.value) { if ($s.origin -eq "cli") { Start-Process $exe -ArgumentList @("session","close","--session",$s.sessionId,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\s_c.json" } }
$needle = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("5b2p6Imy5Lid5Y2w6K6+6K6h"))
$proj = Get-ChildItem "C:\Users\11059\Documents\LCEDA-Pro\example-projects" -Filter *.eprj2 | Where-Object { $_.Name -match [regex]::Escape($needle) } | Select-Object -First 1
Start-Process $exe -ArgumentList @("open","--path",$proj.FullName,"--headless","true") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p3_open.json"
$sid = (Get-Content "$env:TEMP\p3_open.json" -Raw | ConvertFrom-Json).value.sessionId
"SID=$sid"
foreach ($step in @("a","b","c")) {
  $to = @{ a = 45000; b = 90000; c = 120000 }[$step]
  Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\p3_$step.js","--timeout",$to) -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p3_$step.json"
  "=== STEP $step ==="
  $r = Get-Content "$env:TEMP\p3_$step.json" -Raw
  if ($r.Length -gt 1800) { $r = $r.Substring(0, 1800) }
  $r
}
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p3_close.json"
"DONE"
