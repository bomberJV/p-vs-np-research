# Kernel replay (stock leanchecker) of the two OpenAI proofs built in $env:USERPROFILE\pnp-lean\oab.
# Written by Claude, 2026-11-29.  Usage: powershell -File run-check3.ps1 [-T 5]
# One process per proof. Arguments are module-name prefixes (leanchecker walks every .olean on the
# search path once per argument), so each process gets only the few prefixes that cover its proof.
# The VP != VNP process also replays the modules it built from the three patched third-party
# packages (Cslib, Complexity, Lemmata) and from OAI.Computability.BinPacking, which the proof imports.
# -T caps worker threads: every concurrent replay maps its own copy of all imported oleans.
param([int]$T = 5)
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$env:LEAN_NUM_THREADS = "$T"
$dir = "$env:USERPROFILE\pnp-lean\logs"
$log = Join-Path $dir 'oab-check.log'
Set-Location "$env:USERPROFILE\pnp-lean\oab"
"=== OAB CHECK RUN $(Get-Date -Format o) openai/math $(git -C ..\oam rev-parse HEAD) LEAN_NUM_THREADS=$T" | Out-File -Encoding utf8 $log
$lib = (Resolve-Path '.lake\build\lib\lean').Path
"oleans under OAI\Algorithms\SubexponentialSAT: $((Get-ChildItem -Recurse -File "$lib\OAI\Algorithms\SubexponentialSAT" -Filter *.olean | Measure-Object).Count)" | Out-File -Append -Encoding utf8 $log
"oleans under OAI\Computability: $((Get-ChildItem -Recurse -File "$lib\OAI\Computability" -Filter *.olean | Measure-Object).Count)" | Out-File -Append -Encoding utf8 $log
foreach ($n in 'cslib','complexitylib','lemmata') {
  $d = if ($n -eq 'lemmata') { ".lake\packages\lemmata\lean\.lake\build\lib\lean" } else { ".lake\packages\$n\.lake\build\lib\lean" }
  "oleans built in ${n}: $((Get-ChildItem -Recurse -File $d -Filter *.olean -ErrorAction SilentlyContinue | Measure-Object).Count)" | Out-File -Append -Encoding utf8 $log
}
$jobs = @(
  @{ N = 'eth';   A = @('OAI.Algorithms.SubexponentialSAT') },
  @{ N = 'vpvnp'; A = @('OAI.Computability.VPVNP', 'OAI.Computability.BinPacking', 'Cslib', 'Complexity', 'Lemmata') }
)
$procs = @()
foreach ($j in $jobs) {
  $out = Join-Path $dir "oab-replay-$($j.N).out"; $err = Join-Path $dir "oab-replay-$($j.N).err"
  "START $($j.N) prefixes=$($j.A -join ' ') at=$(Get-Date -Format T)" | Out-File -Append -Encoding utf8 $log
  $p = Start-Process -FilePath lake.exe -ArgumentList (@('env', 'leanchecker', '-v') + $j.A) -NoNewWindow -PassThru `
        -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle
  $procs += [pscustomobject]@{ N = $j.N; P = $p; T0 = Get-Date }
}
foreach ($x in $procs) {
  $x.P.WaitForExit()
  "REPLAY $($x.N) exit=$($x.P.ExitCode) at=$($x.P.ExitTime.ToString('T')) seconds=$([int]($x.P.ExitTime-$x.T0).TotalSeconds)" | Out-File -Append -Encoding utf8 $log
  Get-Content (Join-Path $dir "oab-replay-$($x.N).err") -ErrorAction SilentlyContinue | Select-Object -First 20 |
    ForEach-Object { "  stderr: $_" } | Out-File -Append -Encoding utf8 $log
}
"=== OAB CHECK DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
