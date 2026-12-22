$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
$procs = Get-Process lceda-pro -ErrorAction SilentlyContinue | Select-Object Id,SessionId | ConvertTo-Json -Compress
"PROCS=$procs"
$out = "$env:TEMP\recheck_sess.txt"
Remove-Item $out -ErrorAction SilentlyContinue
Start-Process $exe -ArgumentList @("session","list") -Wait -NoNewWindow -RedirectStandardOutput $out
"SESS: " + [string](Get-Content $out -Raw)
"END"
