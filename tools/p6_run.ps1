$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
# 关掉可能卡住的旧 CLI 会话
Start-Process $exe -ArgumentList @("session","close","--session","da299ebb-291a-4c11-9e9d-83a19022a3cc","--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\c0.json"
Start-Sleep 3
$needle = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("5b2p6Imy5Lid5Y2w6K6+6K6h"))
$proj = (Get-ChildItem "C:\Users\11059\Documents\LCEDA-Pro\example-projects" -Filter *.eprj2 | Where-Object { $_.Name -match [regex]::Escape($needle) } | Select-Object -First 1).FullName
Start-Process $exe -ArgumentList @("open","--path",$proj,"--headless","false") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p6o.json"
$sid = (Get-Content "$env:TEMP\p6o.json" -Raw | ConvertFrom-Json).value.sessionId
"SID=$sid"
Start-Sleep 10
foreach ($s in @("pages","open","netlist","bom","png","drc")) {
  $f = "$env:TEMP\p6_$s.json"
  Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\p6_$s.js","--timeout","30000") -Wait -NoNewWindow -RedirectStandardOutput $f
  "=== $s ==="
  $r = Get-Content $f -Raw
  if ($r.Length -gt 600) { $r = $r.Substring(0,600) }
  $r
}
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p6c.json"
"END"
