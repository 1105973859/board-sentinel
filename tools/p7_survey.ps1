$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
$dir = "C:\Users\11059\Documents\LCEDA-Pro\example-projects"
$i = 0
foreach ($p in Get-ChildItem $dir -Filter *.eprj2) {
  $i++
  "=== S$i"
  Start-Process $exe -ArgumentList @("open","--path",$p.FullName,"--headless","false") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p7o_$i.json"
  $j = Get-Content "$env:TEMP\p7o_$i.json" -Raw | ConvertFrom-Json
  if (-not $j.ok) { "  OPEN_FAIL"; continue }
  $sid = $j.value.sessionId
  Start-Sleep 6
  Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\p7_pages.js","--timeout","20000") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p7p_$i.json"
  "  PAGES: " + [string](Get-Content "$env:TEMP\p7p_$i.json" -Raw)
  Start-Process $exe -ArgumentList @("invoke","--session",$sid,"--code-file","$env:USERPROFILE\p7_pcbs.js","--timeout","20000") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p7b_$i.json"
  "  PCBS: " + [string](Get-Content "$env:TEMP\p7b_$i.json" -Raw)
  Start-Process $exe -ArgumentList @("session","close","--session",$sid,"--destroy") -Wait -NoNewWindow -RedirectStandardOutput "$env:TEMP\p7c_$i.json"
}
"END"
