$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
# 起一个空白编辑器承载建工程操作（可见窗口，用户桌面）
Start-Process $exe -ArgumentList @("open","--headless","false") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p8o.json"
$sid = (Get-Content "$env:TEMP\p8o.json" -Raw | ConvertFrom-Json).value.sessionId
"SID=$sid"
Start-Sleep 8
Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\p8_create.js","--timeout","120000") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p8.json"
"CREATE: " + [string](Get-Content "$env:TEMP\p8.json" -Raw)
Start-Sleep 3
Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p8c.json"
"END"
