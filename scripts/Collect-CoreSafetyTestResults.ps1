[CmdletBinding()]
param([switch]$PushToGit)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Invoke-GitText {
    param([string[]]$GitArgs)
    $output = & git @GitArgs 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "git $($GitArgs -join ' ') failed: $($output -join [Environment]::NewLine)"
    }
    return ($output -join [Environment]::NewLine).Trim()
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$runnerRelative = "scripts/test-core-command-safety.sh"
$runnerPath = Join-Path $repoRoot $runnerRelative
$resultsRelative = "modules/core-command-safety/tests/results/user-requested"
$resultsPath = Join-Path $repoRoot $resultsRelative

if (-not (Test-Path -LiteralPath $runnerPath -PathType Leaf)) { throw "Canonical test runner not found: $runnerRelative" }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git is required." }
if (-not (Get-Command bash -ErrorAction SilentlyContinue)) { throw "Bash is required. Install Git for Windows (Git Bash) or another supported Bash runtime." }

$branchName = Invoke-GitText -GitArgs @("branch", "--show-current")
if ($PushToGit -and $branchName -ne "community-development") { throw "Refusing Git delivery from branch '$branchName'; expected community-development." }

$startingStatus = & git status --porcelain
if ($LASTEXITCODE -ne 0) { throw "Unable to inspect Git worktree status." }
if ($PushToGit -and $startingStatus) { throw "Refusing Git delivery because the starting worktree is not clean. Commit or stash existing changes first." }

$originUrl = ""
if ($PushToGit) {
    $originUrl = Invoke-GitText -GitArgs @("remote", "get-url", "origin")
    if ($originUrl -notmatch "(?i)(github\.com[:/]zonedeth5/Lovense-Multi-Game-Companion)(\.git)?$") {
        throw "Refusing Git delivery: origin does not identify zonedeth5/Lovense-Multi-Game-Companion."
    }
}

$sourceCommit = Invoke-GitText -GitArgs @("rev-parse", "HEAD")
$runnerBlob = Invoke-GitText -GitArgs @("rev-parse", "HEAD:$runnerRelative")
$timestamp = [DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")
$reportName = "user-requested-core-safety-$timestamp.md"
New-Item -ItemType Directory -Force -Path $resultsPath | Out-Null
$reportPath = Join-Path $resultsPath $reportName
$reportRelative = "$resultsRelative/$reportName"

$javaVersion = "NOT_AVAILABLE"
$javacVersion = "NOT_AVAILABLE"
if (Get-Command java -ErrorAction SilentlyContinue) { $javaVersion = (& java -version 2>&1 | Out-String).Trim() }
if (Get-Command javac -ErrorAction SilentlyContinue) { $javacVersion = (& javac -version 2>&1 | Out-String).Trim() }

$stdoutFile = [IO.Path]::GetTempFileName()
$stderrFile = [IO.Path]::GetTempFileName()
$testExitCode = 125
$launchError = ""
$startUtc = [DateTime]::UtcNow
try {
    $process = Start-Process -FilePath (Get-Command bash).Source -ArgumentList @($runnerRelative) -WorkingDirectory $repoRoot -RedirectStandardOutput $stdoutFile -RedirectStandardError $stderrFile -NoNewWindow -Wait -PassThru
    $testExitCode = $process.ExitCode
}
catch {
    $launchError = $_.Exception.Message
    $testExitCode = 125
}
finally {
    $endUtc = [DateTime]::UtcNow
}
$stdout = if (Test-Path $stdoutFile) { Get-Content -Raw -LiteralPath $stdoutFile } else { "" }
$stderr = if (Test-Path $stderrFile) { Get-Content -Raw -LiteralPath $stderrFile } else { "" }
if ($launchError) { $stderr = ($stderr + [Environment]::NewLine + "COLLECTOR_LAUNCH_ERROR: " + $launchError).Trim() }
Remove-Item -Force -ErrorAction SilentlyContinue $stdoutFile, $stderrFile

$testState = if ($testExitCode -eq 0) { "PASS" } else { "FAIL_OR_NOT_COMPLETED" }
$pushState = if ($PushToGit) { "REQUESTED; PENDING" } else { "NOT_REQUESTED" }
$report = @"
# User-Requested Core Safety Test Run

- Run ID: URT-RUN-$timestamp
- Started UTC: $($startUtc.ToString("o"))
- Finished UTC: $($endUtc.ToString("o"))
- Branch: $branchName
- Source commit: $sourceCommit
- Runner path: $runnerRelative
- Runner Git blob: $runnerBlob
- Command: bash $runnerRelative
- Result: $testState
- Exit code: $testExitCode
- Git delivery: $pushState

## Environment

- OS: $([Environment]::OSVersion.VersionString)
- PowerShell: $($PSVersionTable.PSVersion.ToString())
- Java: $javaVersion
- Javac: $javacVersion

## Standard output

~~~~text
$stdout
~~~~

## Standard error

~~~~text
$stderr
~~~~

## Evidence boundary

This report captures the local canonical offline Java test runner only. A zero exit code means the invoked harnesses completed successfully for this source checkout; it does not establish live-game, account, bridge, network, or physical-device behavior. Assertion/scenario counts are taken from the captured harness output, not inferred by this script. Git delivery status is reported separately from test status.
"@
Set-Content -LiteralPath $reportPath -Value $report -Encoding UTF8

$ledgerRelative = "modules/core-command-safety/tests/USER_REQUESTED_TESTS_LEDGER.md"
$ledgerPath = Join-Path $repoRoot $ledgerRelative
if (-not (Test-Path -LiteralPath $ledgerPath -PathType Leaf)) { throw "User-requested test ledger not found." }
$ledgerEntry = @"

### URT-RUN-$timestamp

- Timestamp: $($startUtc.ToString("o")) to $($endUtc.ToString("o"))
- Branch/source: $branchName / $sourceCommit
- Runner blob: $runnerBlob
- Command: bash $runnerRelative
- Result/exit: $testState / $testExitCode
- Consolidated output: $reportRelative
- Delivery: $(if ($PushToGit) { "PUSH_REQUESTED; actual push result printed by collector" } else { "LOCAL_ONLY" })
- Evidence: captured local canonical offline harness stdout/stderr; see linked report.
"@
Add-Content -LiteralPath $ledgerPath -Value $ledgerEntry -Encoding UTF8

$pushResult = "NOT_REQUESTED"
if ($PushToGit) {
    try {
        & git add -- $reportRelative $ledgerRelative
        if ($LASTEXITCODE -ne 0) { throw "git add failed." }
        & git commit -m "test(core): record user-requested safety run $timestamp"
        if ($LASTEXITCODE -ne 0) { throw "git commit failed." }
        & git push origin "HEAD:refs/heads/community-development"
        if ($LASTEXITCODE -ne 0) { throw "git push failed; the report commit remains local." }
        $pushCommit = Invoke-GitText -GitArgs @("rev-parse", "HEAD")
        $pushResult = "PUSHED; commit=$pushCommit"
        Write-Output $pushResult
    }
    catch {
        $pushResult = "FAILED_OR_PENDING: $($_.Exception.Message)"
        Write-Warning $pushResult
    }
}

Write-Output "Report: $reportRelative"
Write-Output "Test result: $testState (exit $testExitCode)"
Write-Output "Git delivery: $pushResult"

if ($PushToGit -and $pushResult -notlike "PUSHED;*") { exit 2 }
exit $testExitCode
