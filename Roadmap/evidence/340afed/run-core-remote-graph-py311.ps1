param([Parameter(Mandatory)][ValidateSet('candidate', 'reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$work = Join-Path $root '.juncture-parity-work/clean-origin-340afed-cp311'
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/core-py311-remote-$OnlySide"
$environment = Join-Path $work "core-env-$OnlySide"
$python = Join-Path $environment 'bin/python'
$cli = Join-Path $environment 'bin/langgraph'
$project = Join-Path $work "stage-$OnlySide/libs/langgraph/libs/langgraph"
$apiOut = Join-Path $evidence 'api.out.log'
$apiErr = Join-Path $evidence 'api.err.log'
$testOut = Join-Path $evidence 'test-run.json'
$testErr = Join-Path $evidence 'test-run.err.log'
if (-not (Test-Path $python) -or -not (Test-Path $cli) -or -not (Test-Path (Join-Path $project 'tests/example_app/langgraph.json'))) { throw "Pinned core remote graph inputs are incomplete for $OnlySide." }
New-Item -ItemType Directory -Force $evidence | Out-Null
$env:NO_DOCKER = 'false'
$env:LANGGRAPH_TEST_FAST = '0'
$env:LANGGRAPH_RUNTIME_EDITION = 'inmem'
$env:LANGSMITH_TRACING = 'false'
$env:LANGGRAPH_AUTH_TYPE = 'noop'
$api = $null
try {
  $api = Start-Process -FilePath $cli -ArgumentList @('dev','--config','tests/example_app/langgraph.json','--no-browser','--no-reload','--server-log-level','WARNING','--port','2024') -WorkingDirectory $project -PassThru -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr
  $ready = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { $response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:2024/ok' -TimeoutSec 2; if ($response.StatusCode -eq 200) { $ready = $true; break } } catch { Start-Sleep -Seconds 1 }
    if ($api.HasExited) { break }
  }
  if (-not $ready) { Get-Content $apiErr -Tail 60; throw "Remote graph API did not become ready for $OnlySide." }
  & $python -m parity.run --side $OnlySide --python 3.11 --library langgraph --lane unit --file tests/test_remote_graph.py --environment $environment --artifacts $evidence/artifacts --work-root $work/core-py311-remote-work *> $testOut
  $code = $LASTEXITCODE
  if ($code -ne 0) { Get-Content $testOut -Tail 40; throw "Remote graph test file failed for $OnlySide (exit $code)." }
  Write-Output "$OnlySide CPython 3.11 remote graph file passed."
}
catch { Write-Error $_; exit 1 }
finally { if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue } }
