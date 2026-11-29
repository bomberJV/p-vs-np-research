# Kernel replay (leanchecker) of every compiled module of one project, in parallel chunks.
# Written by Claude, 2026-11-28.  Usage: powershell -File run-check.ps1 -Proj vp-vnp
param([Parameter(Mandatory = $true)][string]$Proj, [int]$W = 8)
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$dir = "$env:USERPROFILE\pnp-lean\logs"
$log = Join-Path $dir "$Proj-check.log"
Set-Location "$env:USERPROFILE\pnp-lean\fm\$Proj"
"=== CHECK RUN $(Get-Date -Format o) project $Proj commit $(git rev-parse HEAD)" | Out-File -Encoding utf8 $log

$lib = (Resolve-Path '.lake\build\lib\lean').Path
$mods = Get-ChildItem -Recurse -File $lib | Where-Object { $_.Name -like '*.olean' } |
  ForEach-Object { ($_.FullName.Substring($lib.Length + 1) -replace '\.olean$', '') -replace '\\', '.' } | Sort-Object
"MODULES=$($mods.Count)" | Out-File -Append -Encoding utf8 $log
$mods | Out-File -Encoding utf8 (Join-Path $dir "$Proj-modules.txt")

$t0 = Get-Date
$procs = @()
for ($i = 0; $i -lt $W; $i++) {
  $chunk = @(); for ($j = $i; $j -lt $mods.Count; $j += $W) { $chunk += $mods[$j] }
  if ($chunk.Count -eq 0) { continue }
  $out = Join-Path $dir "$Proj-replay-$i.out"; $err = Join-Path $dir "$Proj-replay-$i.err"
  $p = Start-Process -FilePath lake.exe -ArgumentList (@('env', 'leanchecker') + $chunk) -NoNewWindow -PassThru `
        -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle
  $procs += [pscustomobject]@{ I = $i; P = $p; N = $chunk.Count }
}
foreach ($x in $procs) {
  $x.P.WaitForExit()
  "REPLAY chunk=$($x.I) modules=$($x.N) exit=$($x.P.ExitCode)" | Out-File -Append -Encoding utf8 $log
  Get-Content (Join-Path $dir "$Proj-replay-$($x.I).err") -ErrorAction SilentlyContinue | Select-Object -First 20 |
    ForEach-Object { "  stderr: $_" } | Out-File -Append -Encoding utf8 $log
}
"=== END replay seconds=$([int]((Get-Date)-$t0).TotalSeconds)" | Out-File -Append -Encoding utf8 $log
"=== CHECK DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
