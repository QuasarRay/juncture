param([ValidateSet('candidate', 'reference')][string]$OnlySide)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$evidence = Join-Path $control 'Roadmap/evidence/c336c8d'
$workRoot = Join-Path $control '.juncture-parity-work'
$referenceInventory = Join-Path $control 'Roadmap/inventory/other.tsv'
$sourceRoots = @{
  candidate = Join-Path $root '.worktrees/juncture-task-status-candidate'
  reference = Join-Path $root 'langgraph'
}
$inventory = Import-Csv -Delimiter "`t" -Path $referenceInventory
$failed = $false
$sides = if ($OnlySide) { @($OnlySide) } else { @('candidate', 'reference') }
foreach ($side in $sides) {
  $envRoot = Join-Path $workRoot "env-langgraph-$side-locked-cp312"
  $python = Join-Path $envRoot 'bin/python'
  $langgraph = Join-Path $envRoot 'bin/langgraph'
  $source = Join-Path $sourceRoots[$side] 'libs/sdk-py/integration'
  $scratch = Join-Path $control ".juncture-scratch-sdk-programs-$side-cp312"
  $app = Join-Path $scratch 'app'
  $logs = Join-Path $evidence "sdk-programs-cp312-$side"
  if (-not (Test-Path $python) -or -not (Test-Path $langgraph) -or -not (Test-Path $source)) { throw "Pinned SDK program inputs are incomplete for $side." }
  if (Test-Path $scratch) { Remove-Item -LiteralPath $scratch -Recurse -Force }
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
  $apiLog = Join-Path $logs 'api.log'
  $apiErr = Join-Path $logs 'api.err.log'
  $api = $null
  $results = @()
  try {
    $api = Start-Process -FilePath $langgraph -ArgumentList @('dev','--config','langgraph.json','--no-browser','--no-reload','--port','2024') -WorkingDirectory $app -PassThru -RedirectStandardOutput $apiLog -RedirectStandardError $apiErr
    $ready = $false
    for ($i = 0; $i -lt 90; $i++) {
      try { $response = Invoke-WebRequest -UseBasicParsing -Uri "$($env:LANGGRAPH_INTEGRATION_URL)/ok" -TimeoutSec 2; if ($response.StatusCode -eq 200) { $ready = $true; break } } catch { Start-Sleep -Seconds 1 }
      if ($api.HasExited) { break }
    }
    if (-not $ready) { Get-Content $apiErr -Tail 40; throw "Local API did not become ready for $side SDK programs." }
    foreach ($script in (Get-ChildItem (Join-Path $app 'scripts') -Filter 'test_*.py' -File | Sort-Object Name)) {
      $scriptName = $script.Name
      $seconds = if ($scriptName -eq 'test_reconnect.py') { 60 } else { 120 }
      $out = Join-Path $logs ($script.BaseName + '.out.log')
      $err = Join-Path $logs ($script.BaseName + '.err.log')
      $proc = Start-Process -FilePath $python -ArgumentList @($script.FullName) -WorkingDirectory $app -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
      $finished = $proc.WaitForExit($seconds * 1000)
      if (-not $finished) { try { $proc.Kill() } catch {}; $proc.WaitForExit(); $status = 'timeout'; $exitCode = $null }
      else { $exitCode = $proc.ExitCode; $status = if ($exitCode -eq 0) { 'pass' } else { 'fail' } }
      $sourcePath = "libs/sdk-py/integration/scripts/$scriptName"
      $ids = @($inventory | Where-Object { $_.lane -eq 'program' -and $_.source.StartsWith($sourcePath + ':') } | ForEach-Object { $_.id } | Sort-Object)
      $results += [ordered]@{ script = $scriptName; ids = $ids; status = $status; exit_code = $exitCode; timeout_seconds = $seconds; stdout = [IO.Path]::GetFileName($out); stderr = [IO.Path]::GetFileName($err) }
      Write-Output "$side $scriptName $status ($($ids -join ','))"
    }
    $sideStatus = if (@($results | Where-Object status -ne 'pass').Count -eq 0) { 'pass' } else { 'fail' }
    $receipt = [ordered]@{ schema = 'juncture-sdk-integration-program-matrix-v1'; pair_commit = 'c336c8dbd3008e124ef0ccc0fe93d92fce177b7e'; side = $side; python = '3.12'; runtime = 'inmem'; graph_fixture = 'libs/sdk-py/integration'; results = $results; status = $sideStatus }
    $receipt | ConvertTo-Json -Depth 8 | Set-Content -Path (Join-Path $evidence "sdk-programs-cp312-$side.json") -NoNewline
    if ($sideStatus -ne 'pass') { $failed = $true }
  }
  catch { $failed = $true; Write-Error $_ }
  finally { if ($api -and -not $api.HasExited) { Stop-Process -Id $api.Id -Force -ErrorAction SilentlyContinue; Wait-Process -Id $api.Id -Timeout 10 -ErrorAction SilentlyContinue } }
}
if ($failed) { exit 1 }
