$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'styles.css'
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash.Substring(0, 12).ToLower()
$filename = "styles.$hash.css"
Copy-Item -LiteralPath $source -Destination (Join-Path $PSScriptRoot $filename) -Force

# A new pathname bypasses CDN caches that ignore query-string versions.
Get-ChildItem -LiteralPath $PSScriptRoot -File -Filter '*.html' | ForEach-Object {
  $html = [IO.File]::ReadAllText($_.FullName)
  $updated = [regex]::Replace($html, 'href="styles(?:\.[a-f0-9]{12})?\.css(?:\?v=\d+)?"', ('href="' + $filename + '"'))
  if ($html -cne $updated) {
    [IO.File]::WriteAllText($_.FullName, $updated, [Text.UTF8Encoding]::new($false))
  }
}
Write-Output "CSS release: $filename"
