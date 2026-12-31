param([Parameter(Mandatory)][ValidateSet('candidate', 'reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$work = Join-Path $root '.juncture-parity-work/clean-origin-340afed-cp312'
$evidence = Join-Path $control "Roadmap/evidence/340afed/sdk-programs/$OnlySide"
$source = Join-Path $work "sdk-stage-$OnlySide/libs/sdk-py/integration"
$sdkPython = Join-Path $work "sdk-env-$OnlySide/bin/python"
$apiCommand = Join-Path $work "sdk-api-env-$OnlySide/bin/langgraph"
$scratch = Join-Path $work "sdk-reconnect-halves-$OnlySide"
$app = Join-Path $scratch 'app'

if (-not (Test-Path $sdkPython) -or -not (Test-Path $apiCommand) -or -not (Test-Path $source)) { throw "Pinned SDK reconnect inputs are incomplete for $OnlySide." }
if (Test-Path $scratch) { throw "Refusing to overwrite existing scratch directory: $scratch" }
New-Item -ItemType Directory -Force $app,$evidence | Out-Null
Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $app -Recurse -Force
$scripts = Join-Path $app 'scripts'
$asyncRunner = Join-Path $scripts '_run_reconnect_async.py'
$syncRunner = Join-Path $scripts '_run_reconnect_sync.py'
Set-Content -Path $asyncRunner -Value "import asyncio`nfrom _common import check_api_reachable`nfrom test_reconnect import run_async`ncheck_api_reachable()`nasyncio.run(run_async())`n" -NoNewline
Set-Content -Path $syncRunner -Value "from _common import check_api_reachable`nfrom test_reconnect import run_sync`ncheck_api_reachable()`nrun_sync()`n" -NoNewline
$env:TMPDIR = $scratch
$env:TEMP = $scratch
$env:TMP = $scratch
$env:LANGGRAPH_RUNTIME_EDITION = 'inmem'
$env:LANGSMITH_TRACING = 'false'
$env:LANGGRAPH_AUTH_TYPE = 'noop'
$env:LANGGRAPH_INTEGRATION_URL = 'http://127.0.0.1:2024'
$env:FF_OPTIMIZED_STREAMING = 'true'
$apiOut = Join-Path $evidence 'reconnect-api.out.log'
$apiErr = Join-Path $evidence 'reconnect-api.err.log'
$api = $null
$results = @()
$failed = $false
try {
  $api = Start-Process -FilePath $apiCommand -ArgumentList @('dev','--config','langgraph.json','--no-browser','--no-reload','--server-log-level','WARNING','--port','2024') -WorkingDirectory $app -PassThru -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr
  $ready = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { $response = Invoke-WebRequest -UseBasicParsing -Uri "$($env:LANGGRAPH_INTEGRATION_URL)/ok" -TimeoutSec 2; if ($response.StatusCode -eq 200) { $ready = $true; break } } catch { Start-Sleep -Seconds 1 }
    if ($api.HasExited) { break }
  }
  if (-not $ready) { Get-Content $apiErr -Tail 60; throw "Local API did not become ready for $OnlySide reconnect halves." }
  foreach ($item in @(@{ id = 'S013'; name = 'async'; script = $asyncRunner }, @{ id = 'S014'; name = 'sync'; script = $syncRunner })) {
    $out = Join-Path $evidence "reconnect-$($item.name).out.log"
    $err = Join-Path $evidence "reconnect-$($item.name).err.log"
    $proc = Start-Process -FilePath $sdkPython -ArgumentList @($item.script) -WorkingDirectory $scripts -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
    $seconds = 75
    $finished = $proc.WaitForExit($seconds * 1000)
    if (-not $finished) { try { $proc.Kill() } catch {}; $proc.WaitForExit(); $status = 'timeout'; $exitCode = $null }
    else { $exitCode = $proc.ExitCode; $status = if ($exitCode -eq 0) { 'pass' } else { 'fail' } }
    $results += [ordered]@{ id = $item.id; half = $item.name; status = $status; exit_code = $exitCode; timeout_seconds = $seconds; stdout = [IO.Path]::GetFileName($out); stderr = [IO.Path]::GetFileName($err) }
    Write-Output "$OnlySide $($item.id) reconnect $($item.name) $status"
  }
  $sideStatus = if (@($results | Where-Object status -ne 'pass').Count -eq 0) { 'pass' } else { 'fail' }
  $receipt = [ordered]@{ schema = 'juncture-sdk-reconnect-halves-v1'; pair_commit = '340afed07e1b7e40544f5cfdf6a2e02ecd50a39b'; side = $OnlySide; python = '3.12.16'; runtime = 'inmem'; results = $results; status = $sideStatus }
  $receipt | ConvertTo-Json -Depth 8 | Set-Content -Path (Join-Path $evidence 'reconnect-halves-receipt.json') -NoNewline
  if ($sideStatus -ne 'pass') { $failed = $true }
}
catch { $failed = $true; Write-Error $_ }
finally { if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue } }
if ($failed) { exit 1 }
