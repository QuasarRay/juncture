param(
  [Parameter(Mandatory)]
  [ValidateSet('3.11', '3.12', '3.13', '3.14')]
  [string]$PythonVersion
)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$evidence = Join-Path $control 'Roadmap/evidence/c336c8d'
$artifactDir = Join-Path $evidence 'current-matrix-artifacts'
$workRoot = Join-Path $control '.juncture-parity-work'
$minor = $PythonVersion.Replace('.', '')
$apiVersion = if ($PythonVersion -eq '3.14') { '3.13' } else { $PythonVersion }
$apiMinor = $apiVersion.Replace('.', '')
$sourceRoots = @{
  candidate = Join-Path $root '.worktrees/juncture-task-status-candidate'
  reference = Join-Path $root 'langgraph'
}
$failure = $false
foreach ($side in @('candidate', 'reference')) {
  $apiEnvName = if ($PythonVersion -eq '3.12') { "env-langgraph-$side-locked-cp312" } else { "env-langgraph-$side-exact-cp$apiMinor" }
  $apiEnv = Join-Path $workRoot $apiEnvName
  $sdkEnv = if ($PythonVersion -eq '3.12') { $apiEnv } else { Join-Path $workRoot "env-sdk-py-$side-exact-cp$minor" }
  $fixtureSource = Join-Path $sourceRoots[$side] 'libs/sdk-py/integration'
  $scratch = Join-Path $control ".juncture-scratch-sdk-integration-$side-cp$minor"
  $app = Join-Path $scratch 'app'
  $apiLog = Join-Path $evidence "sdk-api-$side-cp$minor.log"
  $apiErr = Join-Path $evidence "sdk-api-$side-cp$minor.err.log"
  $matrixLog = Join-Path $evidence "sdk-integration-$side-cp$minor.log"
  $apiExe = Join-Path $apiEnv 'bin/langgraph'
  $sdkPython = Join-Path $sdkEnv 'bin/python'
  if (-not (Test-Path $fixtureSource) -or -not (Test-Path $sdkPython) -or -not (Test-Path $apiExe)) { throw "Pinned SDK/API environment is incomplete for $side CPython $PythonVersion." }
  if (Test-Path $scratch) { Remove-Item -LiteralPath $scratch -Recurse -Force }
  New-Item -ItemType Directory -Force $app,$artifactDir | Out-Null
  Get-ChildItem -LiteralPath $fixtureSource -Force | Copy-Item -Destination $app -Recurse -Force
  $env:TMPDIR = $scratch
  $env:TEMP = $scratch
  $env:TMP = $scratch
  $env:LANGGRAPH_RUNTIME_EDITION = 'inmem'
  $env:LANGSMITH_TRACING = 'false'
  $env:LANGGRAPH_AUTH_TYPE = 'noop'
  $env:LANGGRAPH_INTEGRATION_URL = 'http://127.0.0.1:2024'
  $env:FF_OPTIMIZED_STREAMING = 'true'
  $api = $null
  try {
    $api = Start-Process -FilePath $apiExe -ArgumentList @('dev','--config','langgraph.json','--no-browser','--no-reload','--port','2024') -WorkingDirectory $app -PassThru -RedirectStandardOutput $apiLog -RedirectStandardError $apiErr
    $ready = $false
    for ($i = 0; $i -lt 90; $i++) {
      try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri "$($env:LANGGRAPH_INTEGRATION_URL)/ok" -TimeoutSec 2
        if ($response.StatusCode -eq 200) { $ready = $true; break }
      } catch { Start-Sleep -Seconds 1 }
      if ($api.HasExited) { break }
    }
    if (-not $ready) { Get-Content $apiErr -Tail 40; throw "Local API did not become ready for $side CPython $PythonVersion." }
    & $sdkPython (Join-Path $control 'parity/matrix.py') --side $side --python $PythonVersion --library sdk-py --lane integration --environment $sdkEnv --artifacts $artifactDir --work-root $workRoot *> $matrixLog
    $code = $LASTEXITCODE
    Get-Content $matrixLog -Tail 8
    if ($code -ne 0) { $failure = $true; Write-Error "SDK integration matrix failed for $side CPython $PythonVersion (exit $code)." }
    else { Write-Output "SDK integration $side CPython $PythonVersion passed." }
  }
  catch { $failure = $true; Write-Error $_ }
  finally {
    if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue }
  }
  if ($failure) { break }
}
if ($failure) { exit 1 }
