param([Parameter(Mandatory)][ValidateSet('candidate', 'reference')][string]$OnlySide,[Parameter(Mandatory)][ValidateSet('3.11','3.12','3.13','3.14')][string]$PythonVersion)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$versionDigits = $PythonVersion.Replace('.', '')
$work = Join-Path $root ".juncture-parity-work/clean-origin-340afed-cp$versionDigits"
$environment = Join-Path $work "env-langgraph-cli-$OnlySide"
if (-not (Test-Path (Join-Path $environment 'bin/python'))) { $environment = Join-Path $work "cli-env-$OnlySide" }
$project = Join-Path $work "stage-langgraph-cli-$OnlySide/libs/cli"
if (-not (Test-Path (Join-Path $project 'tests/integration_tests/test_cli.py'))) { $project = Join-Path $work "fresh-stage-langgraph-cli-$OnlySide/libs/cli" }
$python = Join-Path $environment 'bin/python'
$test = Join-Path $project 'tests/integration_tests/test_cli.py'
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/cli-template-py$versionDigits"
$junit = Join-Path $evidence "$OnlySide.xml"
$log = Join-Path $evidence "$OnlySide.log"
if (-not (Test-Path $python) -or -not (Test-Path $test)) { throw "Pinned CLI template test inputs are incomplete for $OnlySide CPython $PythonVersion." }
New-Item -ItemType Directory -Force $evidence | Out-Null
Push-Location $project
try {
  & $python -m pytest -q -o addopts= --junitxml=$junit "$test::test_template_urls_work" *> $log
  if ($LASTEXITCODE -ne 0) { Get-Content $log -Tail 80; throw "CLI template URL tests failed for $OnlySide CPython $PythonVersion (exit $LASTEXITCODE)." }
  Get-Content $log -Tail 12
}
finally { Pop-Location }
