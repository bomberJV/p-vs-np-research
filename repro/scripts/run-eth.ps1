# Rebuild of anthropics/formal-math eth/ at the cloned commit. Written by Claude, 2026-11-28.
# Steps: fetch the compiled Mathlib cache, build from source, print the axioms of the two theorems.
$ErrorActionPreference = 'Continue'
$env:Path = "$env:USERPROFILE\.elan\bin;" + $env:Path
$log = "$env:USERPROFILE\pnp-lean\logs\eth-build.log"
Set-Location "$env:USERPROFILE\pnp-lean\fm\eth"

function Step($name, $block) {
  $t0 = Get-Date
  "=== START $name $($t0.ToString('o'))" | Out-File -Append -Encoding utf8 $log
  & $block 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log
  $code = $LASTEXITCODE
  "=== END $name exit=$code seconds=$([int]((Get-Date)-$t0).TotalSeconds)" | Out-File -Append -Encoding utf8 $log
  return $code
}

"=== RUN $(Get-Date -Format o) commit $(git rev-parse HEAD)" | Out-File -Encoding utf8 $log
$c = Step 'cache-get' { lake exe cache get }
$mathlibOlean = '.lake\packages\mathlib\.lake\build\lib\lean\Mathlib.olean'
if (-not (Test-Path $mathlibOlean)) {
  "=== ABORT compiled Mathlib not present after cache get; not building Mathlib from source" | Out-File -Append -Encoding utf8 $log
  exit 1
}
$b = Step 'build' { lake build }
if ($b -ne 0) {
  "=== ABORT build failed" | Out-File -Append -Encoding utf8 $log
  exit 1
}
$a = Step 'print-axioms' { lake env lean scripts/PrintAxioms.lean }
"=== ALL DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
