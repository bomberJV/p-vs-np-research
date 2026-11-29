# Phase 2 of the OpenAI rebuild: waits for phase 1 (ETH) to finish, compares the ETH statement with the
# Comparator challenge, then adds the three packages the VP != VNP proof imports, applies OpenAI's
# compatibility patches to them, builds OAI.Computability.VPVNP.ClassSeparation and prints its axioms.
# Written by Claude, 2026-11-28.  Usage: powershell -File run-oab2.ps1 [-Threads 16]
# (ASCII only: Windows PowerShell 5.1 reads a script without a byte-order mark as ANSI.)
param([int]$Threads = 16)
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$env:GIT_CONFIG_COUNT = '2'
$env:GIT_CONFIG_KEY_0 = 'core.autocrlf';  $env:GIT_CONFIG_VALUE_0 = 'false'
$env:GIT_CONFIG_KEY_1 = 'core.longpaths'; $env:GIT_CONFIG_VALUE_1 = 'true'
$dir = "$env:USERPROFILE\pnp-lean\logs"
$ws  = "$env:USERPROFILE\pnp-lean\oab"
$oam = "$env:USERPROFILE\pnp-lean\oam"
$log = Join-Path $dir 'oab-vpvnp.log'
$enc = New-Object System.Text.UTF8Encoding($false)
function Say([string]$s) { $s | Out-File -Append -Encoding utf8 $log }
function Step([string]$name, [scriptblock]$body) {
  $t = Get-Date
  Say "=== STEP $name start $(Get-Date -Format o)"
  $global:LASTEXITCODE = 0
  & $body 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log
  $code = $LASTEXITCODE
  Say "=== STEP $name exit=$code seconds=$([int]((Get-Date)-$t).TotalSeconds)"
  return $code
}
function Stop-Here([string]$where) { Say "=== OAB2 STOPPED at $where $(Get-Date -Format o)"; exit 1 }

"=== OAB2 RUN $(Get-Date -Format o) threads=$Threads (waiting for phase 1)" | Out-File -Encoding utf8 $log
while ($true) {
  $p1 = Get-Content (Join-Path $dir 'oab-eth.log') -ErrorAction SilentlyContinue
  if ($p1 -match '=== OAB DONE') { break }
  if ($p1 -match '=== OAB STOPPED') { Stop-Here 'phase 1 did not finish' }
  Start-Sleep -Seconds 30
}
Say "phase 1 finished; continuing $(Get-Date -Format o)"
Set-Location $ws
$env:LEAN_NUM_THREADS = "$Threads"

# 1. ETH: statement comparison against OpenAI's Comparator challenge file.
$null = Step 'build ETH challenge' { lake build '+ComparatorChallenges.SubexponentialSAT' }
$null = Step 'compare ETH' { lake env lean --run scripts\Compare.lean ComparatorChallenges.SubexponentialSAT OAI.Algorithms.SubexponentialSAT.Main OAI.Algorithms.SubexponentialSAT.SqrtLogSpace.exact_count_and_sat }

# 2. Workspace for VP != VNP: add the three packages it imports, at the pins of ..\oam\lean\lakefile.lean,
#    declared before mathlib so that the mathlib pin wins (same order as OpenAI's lakefile).
$cur = [System.IO.File]::ReadAllText("$ws\lakefile.lean", $enc)
if ($cur -notmatch 'require complexitylib') {
  [System.IO.File]::WriteAllText("$ws\lakefile.phase1.txt", $cur, $enc)
  $add = "-- Phase 2 (added by logs/run-oab2.ps1): packages imported by OAI.Computability.VPVNP, at OpenAI's pins.`n" +
         "-- Their compatibility patches (../oam/lean/patches/*-lean4341.patch) are applied after lake update.`n" +
         "require complexitylib from git`n  `"https://github.com/cslib-community/complexitylib.git`" @ `"242879e6913ca3b29005f7c48536896983d2ad2f`"`n" +
         "require cslib from git`n  `"https://github.com/leanprover/cslib`" @ `"254e30e6d4299c51323aaeaf5f51a4763b375d4a`"`n" +
         "require lemmata from git`n  `"https://github.com/ZIB-IOL/lemmata.git`" @ `"a2dd430f283febd755a6ee6932d0b0fdabfb330c`" / `"lean`"`n`n"
  $marker = 'require mathlib from git'
  if ($cur.IndexOf($marker) -lt 0) { Stop-Here 'lakefile marker not found' }
  $new = $cur.Replace($marker, $add + $marker)
  [System.IO.File]::WriteAllText("$ws\lakefile.lean", $new, $enc)
}
[System.IO.File]::WriteAllText("$ws\scripts\AxiomsVPVNP.lean", "import OAI.Computability.VPVNP.ClassSeparation`n`n#print axioms OAI.Computability.VPVNP.Standalone.vp_ne_vnp`n", $enc)

if ((Step 'lake-update' { lake update }) -ne 0) { Stop-Here 'lake update' }
$mh = (git -C .lake\packages\mathlib rev-parse HEAD)
Say "mathlib HEAD after update: $mh"
if ($mh -ne 'd13f23b723b8a846827a245b89c10fc7d3f11612') { Stop-Here 'mathlib pin moved' }
$null = Step 'pins' {
  foreach ($n in 'complexitylib','cslib','lemmata') { "$n HEAD: $(git -C .lake\packages\$n rev-parse HEAD)" }
  "workspace lean-toolchain: $(Get-Content lean-toolchain)"
}

# 3. OpenAI's compatibility patches, taken byte-exact from the commit (not from the CRLF working tree).
New-Item -ItemType Directory -Force "$ws\patches" | Out-Null
foreach ($n in 'complexitylib','cslib','lemmata') {
  $pf = "$ws\patches\$n-lean4341.patch"
  cmd /c "git -C $oam show HEAD:lean/patches/$n-lean4341.patch > $pf"
  Say "${n}: patch file bytes=$((Get-Item $pf).Length)"
  $target = "$ws\.lake\packages\$n"
  $rev = Step "patch-reverse-check $n" { git -C $target apply --check --reverse $pf }
  if ($rev -eq 0) { Say "${n}: patch already applied"; continue }
  if ((Step "patch-check $n" { git -C $target apply --check $pf }) -ne 0) { Stop-Here "patch check $n" }
  if ((Step "patch-apply $n" { git -C $target apply $pf }) -ne 0) { Stop-Here "patch apply $n" }
  if ((Step "patch-verify $n" { git -C $target apply --check --reverse $pf }) -ne 0) { Stop-Here "patch verify $n" }
  $null = Step "patch-stat $n" { git -C $target diff --stat }
}

# 4. Build, axioms, statement comparison.
$code = Step 'build OAI.Computability.VPVNP.ClassSeparation' { lake build '+OAI.Computability.VPVNP.ClassSeparation' }
if ($code -ne 0) { Stop-Here "build (exit $code)" }
$null = Step 'axioms' { lake env lean scripts\AxiomsVPVNP.lean }
$null = Step 'build VPVNP challenge' { lake build '+ComparatorChallenges.VPVNP' }
$null = Step 'compare VPVNP' { lake env lean --run scripts\Compare.lean ComparatorChallenges.VPVNP OAI.Computability.VPVNP.ClassSeparation OAI.Computability.VPVNP.Standalone.vp_ne_vnp }
Say "=== OAB2 DONE $(Get-Date -Format o)"
