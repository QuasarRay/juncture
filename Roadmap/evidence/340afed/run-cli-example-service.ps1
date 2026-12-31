param(
  [Parameter(Mandatory)][ValidateSet('candidate','reference')][string]$OnlySide,
  [Parameter(Mandatory)][ValidateSet('3.11','3.14')][string]$PythonVersion,
  [Parameter(Mandatory)][string]$Tag
)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$versionDigits = $PythonVersion.Replace('.', '')
$source = if ($OnlySide -eq 'candidate') { Join-Path $root '.worktrees/juncture-task-status-candidate/libs/cli/examples' } else { Join-Path $root 'langgraph/libs/cli/examples' }
$work = Join-Path $root ".juncture-parity-work/clean-origin-340afed-cp$versionDigits"
$environment = Join-Path $work "env-langgraph-cli-$OnlySide"
if (-not (Test-Path (Join-Path $environment 'bin/python'))) { $environment = Join-Path $work "cli-env-$OnlySide" }
$python = Join-Path $environment 'bin/python'
$scratch = Join-Path $work "cli-service-$OnlySide-$versionDigits"
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/cli-service-py$versionDigits-$OnlySide"
$script = Join-Path $root 'langgraph/.github/scripts/run_langgraph_cli_test.py'
$dockerConfig = Join-Path $root '.juncture-parity-work/clean-origin-340afed-compose-227/docker-config'
if (-not (Test-Path $python) -or -not (Test-Path $script)) { throw "Pinned CLI service inputs are incomplete for $OnlySide CPython $PythonVersion." }
if (Test-Path $scratch) { throw "Refusing to overwrite existing CLI service scratch directory: $scratch" }
New-Item -ItemType Directory -Force $scratch,$evidence | Out-Null
Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $scratch -Recurse -Force
Copy-Item -LiteralPath (Join-Path $scratch '.env.example') -Destination (Join-Path $scratch '.env') -Force
$env:DOCKER_CONFIG = $dockerConfig
Push-Location $scratch
try {
  & $python $script -t $Tag *> (Join-Path $evidence 'service.log')
  $exitCode = $LASTEXITCODE
  $receipt = [ordered]@{ side=$OnlySide; python=$PythonVersion; example='A'; image=$Tag; compose='2.27.0'; exit_code=$exitCode; status=if ($exitCode -eq 0) { 'pass' } else { 'fail' } }
  $receipt | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $evidence 'receipt.json')
  Get-Content (Join-Path $evidence 'service.log') -Tail 80
  if ($exitCode -ne 0) { throw "CLI example service smoke test failed for $OnlySide CPython $PythonVersion." }
}
finally { Pop-Location }
