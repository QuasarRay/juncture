param([Parameter(Mandatory)][ValidateSet('candidate','reference')][string]$OnlySide,[Parameter(Mandatory)][ValidateSet('3.11','3.14')][string]$PythonVersion)
$ErrorActionPreference = 'Stop'
$root = '/home/astral/AI'
$control = Join-Path $root 'juncture'
$versionDigits = $PythonVersion.Replace('.', '')
$sourceRoot = if ($OnlySide -eq 'candidate') { Join-Path $root '.worktrees/juncture-task-status-candidate' } else { Join-Path $root 'langgraph' }
$cliRoot = Join-Path $sourceRoot 'libs/cli'
$work = Join-Path $root ".juncture-parity-work/clean-origin-340afed-cp$versionDigits"
$environment = Join-Path $work "env-langgraph-cli-$OnlySide"
if (-not (Test-Path (Join-Path $environment 'bin/langgraph'))) { $environment = Join-Path $work "cli-env-$OnlySide" }
$langgraph = Join-Path $environment 'bin/langgraph'
$evidence = Join-Path $control "Roadmap/evidence/340afed/clean/cli-build-py$versionDigits-$OnlySide"
if (-not (Test-Path $langgraph)) { throw "Pinned CLI executable is missing for $OnlySide CPython $PythonVersion." }
New-Item -ItemType Directory -Force $evidence | Out-Null
$examples = @(
  @{id='A'; path='examples'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='B'; path='examples/graphs'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='C'; path='examples/graphs_reqs_a'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='D'; path='examples/graphs_reqs_b'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='E'; path='js-examples'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='F'; path='js-monorepo-example'; config='apps/agent/langgraph.json'; build='yarn run turbo build'; install='yarn install'; expected_failure=$false},
  @{id='G'; path='python-monorepo-example'; config='apps/agent/langgraph.json'; build=$null; install=$null; expected_failure=$false},
  @{id='H'; path='examples/graph_prerelease_reqs'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='I'; path='examples/graph_prerelease_reqs_fail'; config=$null; build=$null; install=$null; expected_failure=$true},
  @{id='U'; path='uv-examples/simple'; config=$null; build=$null; install=$null; expected_failure=$false},
  @{id='M'; path='uv-examples/monorepo/apps/agent'; config=$null; build=$null; install=$null; expected_failure=$false}
)
$results = @()
foreach ($example in $examples) {
  $project = Join-Path $cliRoot $example.path
  $tag = "juncture-ci-$OnlySide-py$versionDigits-$($example.id.ToLower())"
  $arguments = @('build','-t',$tag)
  if ($example.config) { $arguments += @('-c',$example.config) }
  if ($example.build) { $arguments += @('--build-command',$example.build) }
  if ($example.install) { $arguments += @('--install-command',$example.install) }
  $log = Join-Path $evidence "$($example.id).log"
  Push-Location $project
  try {
    & $langgraph @arguments *> $log
    $exitCode = $LASTEXITCODE
  }
  finally { Pop-Location }
  $accepted = if ($example.expected_failure) { $exitCode -in @(0,1) } else { $exitCode -eq 0 }
  $record = [ordered]@{ example=$example.id; project=$example.path; tag=$tag; exit_code=$exitCode; expected_failure=$example.expected_failure; accepted=$accepted; status=if ($accepted) { 'pass' } else { 'fail' }; log=$log }
  $results += $record
  $record | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $evidence "$($example.id).json")
  Write-Output ("{0} {1} {2} exit={3}" -f $OnlySide,$PythonVersion,$example.id,$exitCode)
  if (-not $accepted) { Get-Content $log -Tail 60; throw "CLI build $($example.id) failed for $OnlySide CPython $PythonVersion." }
  if ($example.expected_failure -and $exitCode -eq 1) {
    $logText = Get-Content -Raw $log
    if ($logText -notmatch 'No matching distribution|Could not find a version|pre-release|prerelease') { throw "CLI build I exited 1 for an unrecognized reason; inspect $log." }
  }
}
$summary = [ordered]@{schema='juncture-cli-build-matrix-v1'; side=$OnlySide; python=$PythonVersion; builds=$results.Count; passed=($results | Where-Object accepted).Count; results=$results; status=if (($results | Where-Object { -not $_.accepted }).Count -eq 0) { 'pass' } else { 'fail' } }
$summary | ConvertTo-Json -Depth 6 | Set-Content -Encoding utf8 (Join-Path $evidence 'matrix.json')
