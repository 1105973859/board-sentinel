$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
$needle = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("5b2p6Imy5Lid5Y2w6K6+6K6h"))
$proj = Get-ChildItem "C:\Users\11059\Documents\LCEDA-Pro\example-projects" -Filter *.eprj2 | Where-Object { $_.Name -match [regex]::Escape($needle) } | Select-Object -First 1
Start-Process $exe -ArgumentList @("open","--path",$proj.FullName,"--headless","true") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p2_open.json"
$j = Get-Content "$env:TEMP\p2_open.json" -Raw | ConvertFrom-Json
$sid = $j.value.sessionId
"SID=$sid"
Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\probe_live2.js","--timeout","180000") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p2_inv.json"
"--- RESULT ---"
Get-Content "$env:TEMP\p2_inv.json" -Raw
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p2_close.json"
