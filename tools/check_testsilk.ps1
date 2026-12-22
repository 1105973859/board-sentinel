$ErrorActionPreference = "Continue"
$dir = Join-Path $env:USERPROFILE "Documents\LCEDA-Pro\projects"
Get-ChildItem $dir -Recurse -Include *.eprj2,*.eprj3 -ErrorAction SilentlyContinue | ForEach-Object {
  $hit = Select-String -Path $_.FullName -Pattern "TESTSILK" -SimpleMatch -Quiet
  Write-Output ($_.Name + "|" + $hit)
}
"END"
