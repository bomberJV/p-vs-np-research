# Post-build checks for eth/. Written by Claude, 2026-11-28.
# 1. Kernel replay (leanchecker) of every compiled module of the eth package, in parallel chunks.
# 2. Axioms of every indexed paper statement (scripts/PrintAxiomsIndex.lean), summarised.
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$dir = "$env:USERPROFILE\pnp-lean\logs"
$log = Join-Path $dir 'eth-check.log'
Set-Location "$env:USERPROFILE\pnp-lean\fm\eth"
"=== CHECK RUN $(Get-Date -Format o) commit $(git rev-parse HEAD)" | Out-File -Encoding utf8 $log

$lib = (Resolve-Path '.lake\build\lib\lean').Path
$mods = Get-ChildItem -Recurse -File $lib | Where-Object { $_.Name -like '*.olean' } |
  ForEach-Object { ($_.FullName.Substring($lib.Length + 1) -replace '\.olean$', '') -replace '\\', '.' } | Sort-Object
"MODULES=$($mods.Count)" | Out-File -Append -Encoding utf8 $log
$mods | Out-File -Encoding utf8 (Join-Path $dir 'eth-modules.txt')

$W = 8
$t0 = Get-Date
$procs = @()
for ($i = 0; $i -lt $W; $i++) {
  $chunk = @(); for ($j = $i; $j -lt $mods.Count; $j += $W) { $chunk += $mods[$j] }
  if ($chunk.Count -eq 0) { continue }
  $out = Join-Path $dir "eth-replay-$i.out"; $err = Join-Path $dir "eth-replay-$i.err"
  $p = Start-Process -FilePath lake.exe -ArgumentList (@('env', 'leanchecker') + $chunk) -NoNewWindow -PassThru `
        -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle
  $procs += [pscustomobject]@{ I = $i; P = $p; N = $chunk.Count }
}
foreach ($x in $procs) {
  $x.P.WaitForExit()
  "REPLAY chunk=$($x.I) modules=$($x.N) exit=$($x.P.ExitCode)" | Out-File -Append -Encoding utf8 $log
  Get-Content (Join-Path $dir "eth-replay-$($x.I).err") -ErrorAction SilentlyContinue | Select-Object -First 20 |
    ForEach-Object { "  stderr: $_" } | Out-File -Append -Encoding utf8 $log
}
"=== END replay seconds=$([int]((Get-Date)-$t0).TotalSeconds)" | Out-File -Append -Encoding utf8 $log

$t1 = Get-Date
$idx = Join-Path $dir 'eth-axioms-index.txt'
& lake env lean scripts/PrintAxiomsIndex.lean 2>&1 | ForEach-Object { "$_" } | Out-File -Encoding utf8 $idx
"INDEX exit=$LASTEXITCODE seconds=$([int]((Get-Date)-$t1).TotalSeconds) lines=$((Get-Content $idx | Measure-Object -Line).Lines)" | Out-File -Append -Encoding utf8 $log
$text = Get-Content $idx -Raw
$sets = [regex]::Matches($text, "depends on axioms:\s*\[([^\]]*)\]") | ForEach-Object { ($_.Groups[1].Value -replace '\s+', ' ').Trim() }
$sets | Group-Object | Sort-Object Count -Descending | ForEach-Object { "AXIOM_SET count=$($_.Count) [$($_.Name)]" } | Out-File -Append -Encoding utf8 $log
"NO_AXIOMS count=$(([regex]::Matches($text, 'does not depend on any axioms')).Count)" | Out-File -Append -Encoding utf8 $log
"=== CHECK DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
