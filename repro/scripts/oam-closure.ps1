# Import closure of selected OpenAI modules (static scan of import lines). Written by Claude, 2026-11-28.
param([string[]]$Roots = @('OAI.Algorithms.SubexponentialSAT.Main','OAI.Computability.VPVNP.ClassSeparation','OAI.Hierarchy.Strict'))
$base = "$env:USERPROFILE\pnp-lean\oam\lean"
$out  = "$env:USERPROFILE\pnp-lean\logs"
$all = @{}; $ext = @{}
foreach ($r in $Roots) {
  $seen = @{}; $queue = New-Object System.Collections.Queue; $queue.Enqueue($r); $missing = @()
  $lines = 0; $bytes = 0; $maxlen = 0
  while ($queue.Count -gt 0) {
    $m = $queue.Dequeue()
    if ($seen.ContainsKey($m)) { continue }
    $f = Join-Path $base (($m -replace '\.', '\') + '.lean')
    if (-not (Test-Path -LiteralPath $f)) { $missing += $m; $seen[$m] = $false; continue }
    $seen[$m] = $true; $all[$m] = $true
    if ($f.Length -gt $maxlen) { $maxlen = $f.Length }
    $bytes += (Get-Item -LiteralPath $f).Length
    foreach ($line in [System.IO.File]::ReadLines($f)) {
      $lines++
      if ($line -match '^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([A-Za-z0-9_\.«»\-]+)') {
        $imp = $Matches[1]
        if ($imp -like 'OAI*' -or $imp -like 'ComparatorChallenges*') { $queue.Enqueue($imp) } else { $ext[$imp] = $true }
      }
    }
  }
  $n = ($seen.GetEnumerator() | Where-Object { $_.Value }).Count
  "ROOT=$r modules=$n lines=$lines mb=$([math]::Round($bytes/1MB,1)) maxpath=$maxlen missing=$($missing -join ',')"
  ($seen.GetEnumerator() | Where-Object { $_.Value } | ForEach-Object { $_.Key } | Sort-Object) |
    Out-File -Encoding utf8 (Join-Path $out ("oam-closure-" + ($r -replace '\.', '_') + ".txt"))
}
"UNION_MODULES=$($all.Count)"
"EXTERNAL_IMPORT_ROOTS=" + ((($ext.Keys | ForEach-Object { ($_ -split '\.')[0] }) | Sort-Object -Unique) -join ',')
"EXTERNAL_NON_MATHLIB=" + ((($ext.Keys | Where-Object { $_ -notlike 'Mathlib*' }) | Sort-Object) -join ',')
($all.Keys | Sort-Object) | Out-File -Encoding utf8 (Join-Path $out 'oam-closure-union.txt')
