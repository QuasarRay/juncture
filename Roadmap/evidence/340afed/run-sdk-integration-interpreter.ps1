param(
  [Parameter(Mandatory)][ValidateSet('candidate', 'reference')][string]$OnlySide,
  [Parameter(Mandatory)][ValidateSet('3.13', '3.14')][string]$PythonVersion
)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$versionDigits = $PythonVersion.Replace('.', '')
$work = Join-Path $root ".juncture-parity-work/clean-origin-340afed-cp$versionDigits"
$apiWork = Join-Path $root '.juncture-parity-work/clean-origin-340afed-cp312'
$appSource = Join-Path $work "stage-langgraph-sdk-$OnlySide/libs/sdk-py/integration"
$sdkPython = Join-Path $work "env-langgraph-sdk-$OnlySide/bin/python"
$apiCommand = Join-Path $apiWork "sdk-api-env-$OnlySide/bin/langgraph"
$scratch = Join-Path $work "sdk-integration-py$versionDigits-$OnlySide"
$app = Join-Path $scratch 'app'
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/sdk-integration-py$versionDigits-$OnlySide-api312"
$artifacts = Join-Path $evidence 'artifacts'

if (-not (Test-Path (Join-Path $appSource 'langgraph.json')) -or -not (Test-Path $sdkPython) -or -not (Test-Path $apiCommand)) { throw "Pinned SDK integration inputs are incomplete for $OnlySide CPython $PythonVersion." }
if (Test-Path $scratch) { throw "Refusing to overwrite existing scratch directory: $scratch" }
New-Item -ItemType Directory -Force $app,$artifacts | Out-Null
Get-ChildItem -LiteralPath $appSource -Force | Copy-Item -Destination $app -Recurse -Force
$env:TMPDIR = $scratch
$env:TEMP = $scratch
$env:TMP = $scratch
$env:LANGGRAPH_RUNTIME_EDITION = 'inmem'
$env:LANGSMITH_TRACING = 'false'
$env:LANGGRAPH_AUTH_TYPE = 'noop'
$env:LANGGRAPH_INTEGRATION_URL = 'http://127.0.0.1:2024'
$env:FF_OPTIMIZED_STREAMING = 'true'
$env:NO_DOCKER = 'false'
$env:LANGGRAPH_TEST_FAST = '0'
$apiOut = Join-Path $evidence 'api.out.log'
$apiErr = Join-Path $evidence 'api.err.log'
$api = $null
try {
  $api = Start-Process -FilePath $apiCommand -ArgumentList @('dev','--config','langgraph.json','--no-browser','--no-reload','--server-log-level','WARNING','--port','2024') -WorkingDirectory $app -PassThru -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr
  $ready = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { $response = Invoke-WebRequest -UseBasicParsing -Uri "$($env:LANGGRAPH_INTEGRATION_URL)/ok" -TimeoutSec 2; if ($response.StatusCode -eq 200) { $ready = $true; break } } catch { Start-Sleep -Seconds 1 }
    if ($api.HasExited) { break }
  }
  if (-not $ready) { Get-Content $apiErr -Tail 60; throw "Local SDK API did not become ready for $OnlySide CPython $PythonVersion." }
  $environment = Join-Path $work "env-langgraph-sdk-$OnlySide"
  $workRoot = Join-Path $work "sdk-integration-py$versionDigits-work-$OnlySide"
  & $sdkPython -m parity.matrix --library sdk-py --side $OnlySide --python $PythonVersion --lane integration --environment $environment --artifacts $artifacts --work-root $workRoot *> (Join-Path $evidence 'matrix-run.log')
  if ($LASTEXITCODE -ne 0) { Get-Content (Join-Path $evidence 'matrix-run.log') -Tail 80; throw "SDK local API integration matrix failed for $OnlySide CPython $PythonVersion (exit $LASTEXITCODE)." }
  Get-Content (Join-Path $evidence 'matrix-run.log') -Tail 12
}
catch { Write-Error $_; exit 1 }
finally { if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue } }
