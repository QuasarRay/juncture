param([Parameter(Mandatory)][ValidateSet('candidate', 'reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$work = Join-Path $root '.juncture-parity-work/clean-origin-340afed-cp312'
$evidence = Join-Path $control 'Roadmap/evidence/340afed/sdk-programs'
$inventoryPath = Join-Path $control 'Roadmap/inventory/other.tsv'
$inventory = Import-Csv -Delimiter "`t" -Path $inventoryPath
$source = Join-Path $work "sdk-stage-$OnlySide/libs/sdk-py/integration"
$sdkPython = Join-Path $work "sdk-env-$OnlySide/bin/python"
$apiCommand = Join-Path $work "sdk-api-env-$OnlySide/bin/langgraph"
$scratch = Join-Path $work "sdk-programs-stage-$OnlySide"
$app = Join-Path $scratch 'app'
$logs = Join-Path $evidence $OnlySide

if (-not (Test-Path $sdkPython) -or -not (Test-Path $apiCommand) -or -not (Test-Path $source)) { throw "Pinned SDK program inputs are incomplete for $OnlySide." }
if (Test-Path $scratch) { throw "Refusing to overwrite existing scratch directory: $scratch" }
New-Item -ItemType Directory -Force $app,$logs | Out-Null
Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $app -Recurse -Force
$env:TMPDIR = $scratch
$env:TEMP = $scratch
$env:TMP = $scratch
$env:LANGGRAPH_RUNTIME_EDITION = 'inmem'
$env:LANGSMITH_TRACING = 'false'
$env:LANGGRAPH_AUTH_TYPE = 'noop'
$env:LANGGRAPH_INTEGRATION_URL = 'http://127.0.0.1:2024'
$env:FF_OPTIMIZED_STREAMING = 'true'
$apiOut = Join-Path $logs 'api.out.log'
$apiErr = Join-Path $logs 'api.err.log'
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
  if (-not $ready) { Get-Content $apiErr -Tail 60; throw "Local API did not become ready for $OnlySide SDK programs." }
  foreach ($script in (Get-ChildItem (Join-Path $app 'scripts') -Filter 'test_*.py' -File | Sort-Object Name)) {
    $seconds = if ($script.Name -eq 'test_reconnect.py') { 180 } else { 120 }
    $out = Join-Path $logs ($script.BaseName + '.out.log')
    $err = Join-Path $logs ($script.BaseName + '.err.log')
    $proc = Start-Process -FilePath $sdkPython -ArgumentList @($script.FullName) -WorkingDirectory $app -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
    $finished = $proc.WaitForExit($seconds * 1000)
    if (-not $finished) { try { $proc.Kill() } catch {}; $proc.WaitForExit(); $status = 'timeout'; $exitCode = $null }
    else { $exitCode = $proc.ExitCode; $status = if ($exitCode -eq 0) { 'pass' } else { 'fail' } }
    $sourcePath = "libs/sdk-py/integration/scripts/$($script.Name)"
    $ids = @($inventory | Where-Object { $_.lane -eq 'program' -and $_.source.StartsWith($sourcePath + ':') } | ForEach-Object { $_.id } | Sort-Object)
    $results += [ordered]@{ script = $script.Name; ids = $ids; status = $status; exit_code = $exitCode; timeout_seconds = $seconds; stdout = [IO.Path]::GetFileName($out); stderr = [IO.Path]::GetFileName($err) }
    Write-Output "$OnlySide $($script.Name) $status ($($ids -join ','))"
  }
  $sideStatus = if (@($results | Where-Object status -ne 'pass').Count -eq 0) { 'pass' } else { 'fail' }
  $receipt = [ordered]@{ schema = 'juncture-sdk-integration-program-matrix-v1'; pair_commit = '340afed07e1b7e40544f5cfdf6a2e02ecd50a39b'; side = $OnlySide; python = '3.12.16'; runtime = 'inmem'; graph_fixture = 'libs/sdk-py/integration'; results = $results; status = $sideStatus }
  $receipt | ConvertTo-Json -Depth 8 | Set-Content -Path (Join-Path $logs 'receipt.json') -NoNewline
  if ($sideStatus -ne 'pass') { $failed = $true }
}
catch { $failed = $true; Write-Error $_ }
finally { if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue } }
if ($failed) { exit 1 }
