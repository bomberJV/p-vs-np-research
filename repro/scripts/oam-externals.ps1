# Per-root external (non-OAI) imports and risky-construct scan over a saved closure list. Written by Claude, 2026-11-28.
param([Parameter(Mandatory = $true)][string]$Root)
$base = "$env:USERPROFILE\pnp-lean\oam\lean"
$list = Get-Content ("$env:USERPROFILE\pnp-lean\logs\oam-closure-" + ($Root -replace '\.', '_') + ".txt")
$ext = @{}; $hits = @{}
$pat = '^\s*(axiom|unsafe|opaque|partial)\b|native_decide|ofReduceBool|implemented_by|@\[extern|\bsorry\b|set_option\s+debug\.|bv_decide|csimp|Lean\.trustCompiler|reduceBool'
foreach ($m in $list) {
  $f = Join-Path $base (($m -replace '\.', '\') + '.lean')
  $n = 0
  foreach ($line in [System.IO.File]::ReadLines($f)) {
    $n++
    if ($line -match '^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([A-Za-z0-9_\.]+)') {
      $imp = $Matches[1]
      if ($imp -notlike 'OAI*' -and $imp -notlike 'Mathlib*') { $ext[$imp] = $true }
    }
    if ($line -match $pat) {
      $k = $Matches[0].Trim()
      if (-not $hits.ContainsKey($k)) { $hits[$k] = New-Object System.Collections.ArrayList }
      if ($hits[$k].Count -lt 6) { $null = $hits[$k].Add("${m}:${n}: " + $line.Trim().Substring(0, [math]::Min(140, $line.Trim().Length))) }
      else { $null = $hits[$k].Add($null) }
    }
  }
}
"ROOT=$Root modules=$($list.Count)"
"EXTERNAL_NON_MATHLIB=" + (($ext.Keys | Sort-Object) -join ',')
foreach ($k in ($hits.Keys | Sort-Object)) {
  "HIT [$k] count=$($hits[$k].Count)"
  $hits[$k] | Where-Object { $_ } | ForEach-Object { "   $_" }
}
