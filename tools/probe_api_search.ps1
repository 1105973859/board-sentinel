$ErrorActionPreference = "Continue"
$exe = "E:\lceda-pro\lceda-pro.exe"
$out = "$env:TEMP\probe"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$kws = @("Bom","Drc","Netlist","Board","Pad","Silk","Manufacture","Screenshot","Png","Project")
foreach ($k in $kws) {
  $f = "$out\api_$k.json"
  Start-Process $exe -ArgumentList @("doc","api","--search",$k) -Wait -NoNewWindow -RedirectStandardOutput $f 2>$null
  $raw = Get-Content $f -Raw
  if ($raw.Length -gt 1400) { $raw = $raw.Substring(0,1400) }
  "=== $k ==="
  $raw
}
