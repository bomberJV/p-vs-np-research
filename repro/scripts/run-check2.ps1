# Kernel replay (leanchecker) of every compiled module of one project, second method.
# Written by Claude, 2026-11-28.  Usage: powershell -File run-check2.ps1 -Proj vp-vnp -W 1
#
# Why a second method: leanchecker treats each argument as a module-name PREFIX and, for every argument,
# walks every .olean on the search path (Mathlib and core included) before it replays anything.
# run-check.ps1 passed one argument per module (1,050 for eth), so it spent hours in that walk and
# never reached the replay (attempt 1: read 0 bytes, ~189 million file-metadata calls per process).
# Here the arguments are the distinct top-level module-name components, which cover the same modules.
param([Parameter(Mandatory = $true)][string]$Proj, [int]$W = 1, [int]$T = 3)
# -T caps leanchecker's worker threads. Each concurrent replay loads its own copy of every imported olean
# (only the first can be memory-mapped), so 8 processes x 20 threads ran out of resources in attempt 1.
$env:LEAN_NUM_THREADS = "$T"
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$dir = "$env:USERPROFILE\pnp-lean\logs"
$log = Join-Path $dir "$Proj-check2.log"
Set-Location "$env:USERPROFILE\pnp-lean\fm\$Proj"
"=== CHECK2 RUN $(Get-Date -Format o) project $Proj commit $(git rev-parse HEAD)" | Out-File -Encoding utf8 $log

$lib = (Resolve-Path '.lake\build\lib\lean').Path
$mods = Get-ChildItem -Recurse -File $lib | Where-Object { $_.Name -like '*.olean' } |
  ForEach-Object { ($_.FullName.Substring($lib.Length + 1) -replace '\.olean$', '') -replace '\\', '.' } | Sort-Object
$roots = $mods | ForEach-Object { ($_ -split '\.')[0] } | Group-Object | Sort-Object Count -Descending
"MODULES=$($mods.Count) ROOTS=$($roots.Count) W=$W LEAN_NUM_THREADS=$T" | Out-File -Append -Encoding utf8 $log

$t0 = Get-Date
$procs = @()
for ($i = 0; $i -lt $W; $i++) {
  $chunk = @(); $n = 0
  for ($j = $i; $j -lt $roots.Count; $j += $W) { $chunk += $roots[$j].Name; $n += $roots[$j].Count }
  if ($chunk.Count -eq 0) { continue }
  $out = Join-Path $dir "$Proj-replay2-$i.out"; $err = Join-Path $dir "$Proj-replay2-$i.err"
  "START chunk=$i roots=$($chunk.Count) modules=$n : $($chunk -join ' ')" | Out-File -Append -Encoding utf8 $log
  $p = Start-Process -FilePath lake.exe -ArgumentList (@('env', 'leanchecker', '-v') + $chunk) -NoNewWindow -PassThru `
        -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle
  $procs += [pscustomobject]@{ I = $i; P = $p; N = $n; R = $chunk.Count }
}
foreach ($x in $procs) {
  $x.P.WaitForExit()
  "REPLAY chunk=$($x.I) roots=$($x.R) modules=$($x.N) exit=$($x.P.ExitCode) at=$(Get-Date -Format T)" | Out-File -Append -Encoding utf8 $log
  Get-Content (Join-Path $dir "$Proj-replay2-$($x.I).err") -ErrorAction SilentlyContinue | Select-Object -First 20 |
    ForEach-Object { "  stderr: $_" } | Out-File -Append -Encoding utf8 $log
}
"=== END replay seconds=$([int]((Get-Date)-$t0).TotalSeconds)" | Out-File -Append -Encoding utf8 $log
"=== CHECK2 DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
