param([Parameter(Mandatory)][ValidateSet('candidate','reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$source = if ($OnlySide -eq 'candidate') { Join-Path $root '.worktrees/juncture-task-status-candidate/libs/cli/js-examples' } else { Join-Path $root 'langgraph/libs/cli/js-examples' }
$scratch = Join-Path $root ".juncture-parity-work/clean-origin-340afed-js-$OnlySide"
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/javascript-example-$OnlySide"
if (-not (Test-Path (Join-Path $scratch 'package.json'))) {
  New-Item -ItemType Directory -Force $scratch | Out-Null
  Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $scratch -Recurse -Force
  Push-Location $scratch
  try {
    npm exec --yes --package=yarn@1.22.22 -- yarn install --frozen-lockfile --non-interactive *> (Join-Path $evidence 'install.log')
    if ($LASTEXITCODE -ne 0) { throw "Frozen Yarn install failed for $OnlySide." }
  }
  finally { Pop-Location }
}
if (-not (Test-Path (Join-Path $scratch 'node_modules/jest/bin/jest.js'))) { throw "Jest is not installed in the $OnlySide scratch tree." }
Push-Location $scratch
try {
  npm install --no-save --package-lock=false --legacy-peer-deps 'typescript@npm:@typescript/typescript6@6.0.2' *> (Join-Path $evidence 'typescript6-alias-install.log')
  if ($LASTEXITCODE -ne 0) { Get-Content (Join-Path $evidence 'typescript6-alias-install.log') -Tail 80; throw "TypeScript 6 compatibility alias install failed for $OnlySide." }
  $unitOutput = Join-Path $evidence 'jest-unit-compatible.json'
  $unitArgs = @('--experimental-vm-modules','node_modules/jest/bin/jest.js','--runInBand','--json',"--outputFile=$unitOutput",'--testPathPatterns=\.test\.ts$','--testPathIgnorePatterns=\.int\.test\.ts$')
  & node @unitArgs *> (Join-Path $evidence 'jest-unit-compatible.log')
  if ($LASTEXITCODE -ne 0) { Get-Content (Join-Path $evidence 'jest-unit-compatible.log') -Tail 80; throw "Jest unit lane failed for $OnlySide." }
  $integrationOutput = Join-Path $evidence 'jest-integration-compatible.json'
  $integrationArgs = @('--experimental-vm-modules','node_modules/jest/bin/jest.js','--runInBand','--json',"--outputFile=$integrationOutput",'--testPathPatterns=\.int\.test\.ts$')
  & node @integrationArgs *> (Join-Path $evidence 'jest-integration-compatible.log')
  if ($LASTEXITCODE -ne 0) { Get-Content (Join-Path $evidence 'jest-integration-compatible.log') -Tail 80; throw "Jest integration lane failed for $OnlySide." }
  $compiler = & node -p "require('typescript').version"
  $receipt = [ordered]@{ side=$OnlySide; node=(node --version); jest='30.5.2'; ts_jest='29.4.15'; typescript_alias=$compiler; unit='pass'; integration='pass'; note='The frozen Yarn lock selects TypeScript 7.0.2, which ts-jest 29 cannot load. This isolated test environment aliases TypeScript to @typescript/typescript6 6.0.2; no source or lockfile is changed.' }
  $receipt | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $evidence 'compatible-receipt.json')
  Get-Content (Join-Path $evidence 'jest-unit-compatible.log') -Tail 8
  Get-Content (Join-Path $evidence 'jest-integration-compatible.log') -Tail 8
}
finally { Pop-Location }
