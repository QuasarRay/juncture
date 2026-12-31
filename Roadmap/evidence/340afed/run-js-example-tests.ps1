param([Parameter(Mandatory)][ValidateSet('candidate','reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$source = if ($OnlySide -eq 'candidate') { Join-Path $root '.worktrees/juncture-task-status-candidate/libs/cli/js-examples' } else { Join-Path $root 'langgraph/libs/cli/js-examples' }
$scratch = Join-Path $root ".juncture-parity-work/clean-origin-340afed-js-locked-$OnlySide"
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/javascript-locked-$OnlySide"
if (-not (Test-Path (Join-Path $source 'yarn.lock'))) { throw "Pinned JavaScript example source is incomplete for $OnlySide." }
if (Test-Path $scratch) {
  if (-not (Test-Path (Join-Path $scratch 'package.json')) -or -not (Test-Path (Join-Path $scratch 'node_modules/jest/bin/jest.js'))) { throw "Existing JavaScript scratch directory is incomplete: $scratch" }
} else {
  New-Item -ItemType Directory -Force $scratch | Out-Null
  Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $scratch -Recurse -Force
}
New-Item -ItemType Directory -Force $evidence | Out-Null
Push-Location $scratch
try {
  npm exec --yes --package=yarn@1.22.22 -- yarn install --frozen-lockfile --non-interactive *> (Join-Path $evidence 'install.log')
  if ($LASTEXITCODE -ne 0) { Get-Content (Join-Path $evidence 'install.log') -Tail 80; throw "Frozen Yarn install failed for $OnlySide." }
  $unitOutput = Join-Path $evidence 'jest-unit.json'
  $unitArgs = @('--experimental-vm-modules','node_modules/jest/bin/jest.js','--runInBand','--json',"--outputFile=$unitOutput",'--testPathPatterns=\.test\.ts$','--testPathIgnorePatterns=\.int\.test\.ts$')
  & node @unitArgs *> (Join-Path $evidence 'jest-unit.log')
  $unitExit = $LASTEXITCODE
  $integrationOutput = Join-Path $evidence 'jest-integration.json'
  $integrationArgs = @('--experimental-vm-modules','node_modules/jest/bin/jest.js','--runInBand','--json',"--outputFile=$integrationOutput",'--testPathPatterns=\.int\.test\.ts$')
  & node @integrationArgs *> (Join-Path $evidence 'jest-integration.log')
  $integrationExit = $LASTEXITCODE
  $compiler = & node -p "require('typescript').version"
  $receipt = [ordered]@{ side=$OnlySide; node=(node --version); jest='30.5.2'; ts_jest='29.4.15'; locked_typescript=$compiler; unit_exit=$unitExit; integration_exit=$integrationExit; status=if ($unitExit -eq 0 -and $integrationExit -eq 0) { 'pass' } else { 'fail' } }
  $receipt | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $evidence 'frozen-lock-receipt.json')
  Get-Content (Join-Path $evidence 'jest-unit.log') -Tail 10
  Get-Content (Join-Path $evidence 'jest-integration.log') -Tail 10
  if ($unitExit -ne 0 -or $integrationExit -ne 0) { throw "Frozen-lock Jest lane failed for $OnlySide; both logs and the receipt are retained." }
}
finally { Pop-Location }
