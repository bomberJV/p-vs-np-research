# Rebuild of selected OpenAI proofs in the minimal workspace $env:USERPROFILE\pnp-lean\oab.
# Written by Claude, 2026-11-28.  Usage: powershell -File run-oab.ps1 -Phase eth [-Threads 12]
#   eth   : toolchain, lake update, Mathlib cache, build OAI.Algorithms.SubexponentialSAT.Main, print axioms
#   build : only (re)build -Target and run -Axioms (for later phases)
param([string]$Phase = 'eth', [int]$Threads = 12,
      [string]$Target = 'OAI.Algorithms.SubexponentialSAT.Main', [string]$Axioms = 'scripts\AxiomsETH.lean')
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
# Git settings for this process tree only (the user's global git config is not touched):
# exact upstream bytes in dependency checkouts, and long paths allowed.
$env:GIT_CONFIG_COUNT = '2'
$env:GIT_CONFIG_KEY_0 = 'core.autocrlf';  $env:GIT_CONFIG_VALUE_0 = 'false'
$env:GIT_CONFIG_KEY_1 = 'core.longpaths'; $env:GIT_CONFIG_VALUE_1 = 'true'
$dir = "$env:USERPROFILE\pnp-lean\logs"
$ws  = "$env:USERPROFILE\pnp-lean\oab"
$log = Join-Path $dir "oab-$Phase.log"
Set-Location $ws

function Step([string]$name, [scriptblock]$body) {
  $t = Get-Date
  "=== STEP $name start $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
  $global:LASTEXITCODE = 0
  & $body 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log
  $code = $LASTEXITCODE
  "=== STEP $name exit=$code seconds=$([int]((Get-Date)-$t).TotalSeconds)" | Out-File -Append -Encoding utf8 $log
  return $code
}

"=== OAB RUN $(Get-Date -Format o) phase=$Phase threads=$Threads target=$Target" | Out-File -Encoding utf8 $log
"openai/math commit: $(git -C ..\oam rev-parse HEAD)" | Out-File -Append -Encoding utf8 $log

if ($Phase -eq 'eth') {
  if ((Step 'toolchain' { elan toolchain install leanprover/lean4:v4.34.1 }) -ne 0) { "=== OAB STOPPED at toolchain" | Out-File -Append -Encoding utf8 $log; exit 1 }
  $null = Step 'versions' { lean --version; lake --version }
  if ((Step 'lake-update' { lake update }) -ne 0) { "=== OAB STOPPED at lake-update" | Out-File -Append -Encoding utf8 $log; exit 1 }
  $null = Step 'pins' {
    "mathlib HEAD: $(git -C .lake\packages\mathlib rev-parse HEAD)"
    "mathlib lean-toolchain: $(Get-Content .lake\packages\mathlib\lean-toolchain)"
    "workspace lean-toolchain: $(Get-Content lean-toolchain)"
    Get-Content lake-manifest.json | Select-String '"name"|"rev"' | ForEach-Object { $_.Line.Trim() }
  }
  if ((Step 'cache-get' { lake exe cache get }) -ne 0) { "=== OAB STOPPED at cache-get" | Out-File -Append -Encoding utf8 $log; exit 1 }
}

$env:LEAN_NUM_THREADS = "$Threads"
$code = Step "build $Target" { lake build "+$Target" }
if ($code -ne 0) { "=== OAB STOPPED at build (exit $code)" | Out-File -Append -Encoding utf8 $log; exit 1 }
$null = Step "axioms $Axioms" { lake env lean $Axioms }
"=== OAB DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
