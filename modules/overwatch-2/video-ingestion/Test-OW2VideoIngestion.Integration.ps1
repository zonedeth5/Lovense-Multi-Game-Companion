[CmdletBinding()]
param(
    [string]$PipelineScript = (Join-Path $PSScriptRoot "Invoke-OW2VideoIngestion.ps1"),
    [string]$OutputRoot = (Join-Path $env:TEMP ("ow2-video-ingest-it-" + [Guid]::NewGuid().ToString("N"))),
    [switch]$KeepArtifacts
)
$ErrorActionPreference = "Stop"
# Run the target script in a separate Windows PowerShell process so native/script
# exit codes are observed reliably and the integration test exercises PS 5.1.
$WindowsPowerShell = Join-Path $env:WINDIR "System32\WindowsPowerShell\v1.0\powershell.exe"
if (-not (Test-Path -LiteralPath $WindowsPowerShell -PathType Leaf)) { throw "Windows PowerShell 5.1 executable not found: $WindowsPowerShell" }

function Assert-IT([bool]$Condition,[string]$Message) {
    if (-not $Condition) { throw "INTEGRATION_TEST_FAIL: $Message" }
    Write-Host ("PASS: " + $Message)
}
function Require-Command([string]$Name) {
    $c = Get-Command $Name -ErrorAction SilentlyContinue
    if (-not $c) { throw "Required test dependency missing: $Name" }
    return $c.Source
}
function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

$ffmpeg = Require-Command "ffmpeg"
$ffprobe = Require-Command "ffprobe"
$rclone = Require-Command "rclone"
if (-not (Test-Path -LiteralPath $PipelineScript -PathType Leaf)) { throw "Pipeline script not found: $PipelineScript" }

$testRoot = [IO.Path]::GetFullPath($OutputRoot)
if (Test-Path -LiteralPath $testRoot) { throw "Refusing to reuse existing test output: $testRoot" }
New-Item -ItemType Directory -Path $testRoot | Out-Null
$fixtureDir = Join-Path $testRoot "fixtures"
$shimDir = Join-Path $testRoot "bin"
$backupRoot = Join-Path $testRoot "drive-backup-local-emulator"
New-Item -ItemType Directory -Path $fixtureDir,$shimDir,$backupRoot | Out-Null

$sourceVideo = Join-Path $fixtureDir "synthetic-source.mp4"
$evidencePath = Join-Path $fixtureDir "synthetic-authority-evidence.txt"
$manifestPath = Join-Path $fixtureDir "synthetic-input-manifest.json"
$downloadShim = Join-Path $shimDir "aria2c.cmd"

# Deterministic synthetic media: no game capture, account access, or external media.
& $ffmpeg -hide_banner -loglevel error -y -f lavfi -i "testsrc=size=320x180:rate=30" -f lavfi -i "sine=frequency=997:sample_rate=48000" -t 21 -c:v mpeg4 -g 30 -q:v 5 -c:a aac -shortest $sourceVideo
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $sourceVideo -PathType Leaf)) { throw "Could not generate synthetic video fixture." }
[IO.File]::WriteAllText($evidencePath,"SYNTHETIC TEST ONLY; NOT REAL RIGHTS EVIDENCE")
$sourceBytes = (Get-Item -LiteralPath $sourceVideo).Length
$sourceHash = Get-Sha256 $sourceVideo

# A local aria2c-compatible shim exercises the downloader call path without network access.
$shim = @'
@echo off
setlocal
if not defined OW2_TEST_DOWNLOAD_SOURCE exit /b 4
if not defined OW2_TEST_DOWNLOAD_DEST exit /b 2
if not exist "%OW2_TEST_DOWNLOAD_DEST%" copy /b /y "%OW2_TEST_DOWNLOAD_SOURCE%" "%OW2_TEST_DOWNLOAD_DEST%" >nul
if errorlevel 1 exit /b 5
exit /b 0
'@
[IO.File]::WriteAllText($downloadShim,$shim,(New-Object System.Text.UTF8Encoding($false)))

$downloadUrl = "https://media.example.org/synthetic-source.mp4"
$sha = [Security.Cryptography.SHA256]::Create()
try {
    $urlHash = ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($downloadUrl)))).Replace("-","").ToLowerInvariant().Substring(0,12)
} finally { $sha.Dispose() }
$cacheDir = Join-Path (Join-Path $testRoot "pipeline-output") "download-cache"
$env:OW2_TEST_DOWNLOAD_SOURCE = $sourceVideo
$env:OW2_TEST_DOWNLOAD_DEST = Join-Path $cacheDir ("OW2-IT-SYNTHETIC-001-" + $urlHash + ".mp4")
$env:PATH = $shimDir + [IO.Path]::PathSeparator + $env:PATH
$aria2Resolved = Get-Command aria2c -ErrorAction Stop
Assert-IT ($aria2Resolved.Source -eq $downloadShim) "synthetic aria2c shim resolves ahead of system commands"

# The URL is deliberately a reserved example domain; the shim intercepts aria2c.
$manifest = [ordered]@{
    manifest_version = "integration-test-only"
    sources = @(
        [ordered]@{
            source_id = "OW2-IT-SYNTHETIC-001"
            title = "Synthetic integration fixture"
            reference_url = "https://media.example.org/synthetic-source.mp4"
            authority_status = "AUTHORIZED"
            authority_evidence_ref = "SYNTHETIC-TEST-ONLY"
            authority_evidence_path = $evidencePath
            authority_evidence_sha256 = (Get-Sha256 $evidencePath)
            source_owner = "SYNTHETIC_FIXTURE"
            authority_basis = "SYNTHETIC_TEST_ONLY"
            authority_reviewed_by = "AUTOMATED_TEST"
            authority_reviewed_at_utc = "2026-12-19T00:00:00Z"
            permitted_purpose = "offline integration test only"
            retention_policy_ref = "test-fixture-retain-until-test-end"
            acquisition_method = "OWNER_SUPPLIED_DIRECT_FILE_URL"
            direct_file_url = "https://media.example.org/synthetic-source.mp4"
            expected_bytes = $sourceBytes
            expected_sha256 = $sourceHash
            upload_date = "2026-12-19"
            patch = "SYNTHETIC"
            map = "SYNTHETIC"
            mode = "SYNTHETIC"
            rank = "SYNTHETIC"
            composition = "SYNTHETIC"
            role = "SUPPORT"
            hero = "SYNTHETIC"
            creator_group_id = "SYNTHETIC"
            match_group_id = "SYNTHETIC"
            events = @()
        }
    )
}
[IO.File]::WriteAllText($manifestPath,(ConvertTo-Json -InputObject $manifest -Depth 20),(New-Object System.Text.UTF8Encoding($false)))

# First run the pipeline's existing unit/self-test suite.
$selfOutput = & $WindowsPowerShell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $PipelineScript -SelfTest 2>&1
$selfExitCode = $LASTEXITCODE
if ($selfExitCode -ne 0) { throw "Pipeline -SelfTest failed (exit $selfExitCode): $($selfOutput -join ' ')" }
Assert-IT (($selfOutput -join " ") -match "PASS: \d+ synthetic assertions") "pipeline built-in synthetic self-tests"

# Run downloader -> probe -> physical chunker -> manifests -> local Drive-backup emulator.
$runOutput = & $WindowsPowerShell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $PipelineScript -InputManifest $manifestPath -OutputRoot (Join-Path $testRoot "pipeline-output") -ChunkSeconds 5 -Materialize -DriveRemotePath (":local:" + $backupRoot) 2>&1
$runExitCode = $LASTEXITCODE
if ($runExitCode -ne 0) { throw "Integrated pipeline execution failed (exit $runExitCode): $($runOutput -join ' ')" }
Assert-IT (($runOutput -join " ") -match "COMPLETE:") "integrated downloader/chunker pipeline completed"

$pipelineRoot = Join-Path $testRoot "pipeline-output"
$batchDirs = @(Get-ChildItem -LiteralPath $pipelineRoot -Directory | Where-Object { $_.Name -like "OW2B-*" })
Assert-IT ($batchDirs.Count -eq 1) "exactly one append-only batch directory created"
$batch = $batchDirs[0].FullName
$batchManifest = Get-Content -LiteralPath (Join-Path $batch "batch_manifest.json") -Raw | ConvertFrom-Json
$summary = Get-Content -LiteralPath (Join-Path $batch "batch_summary_final.json") -Raw | ConvertFrom-Json
$chunkRows = @(Get-Content -LiteralPath (Join-Path $batch "chunk_manifest.jsonl") | Where-Object { $_ } | ForEach-Object { $_ | ConvertFrom-Json })
Assert-IT ($summary.sources_processed -eq 1 -and $summary.sources_blocked -eq 0) "authorized synthetic source accepted and processed"
Assert-IT ($summary.media_bytes_downloaded -eq $sourceBytes) "downloader transfer byte count matches fixture"
Assert-IT ($summary.chunks_created -ge 2 -and $chunkRows.Count -eq $summary.chunks_created) "physical chunk outputs and chunk manifest agree"
Assert-IT (@(Get-ChildItem -LiteralPath (Join-Path $batch "chunks") -Recurse -File).Count -ge 2) "physical chunk files exist"
Assert-IT (Test-Path -LiteralPath (Join-Path $batch "probe_records.jsonl")) "ffprobe provenance record emitted"
$storageLedger = Get-Content -LiteralPath (Join-Path $batch "storage_ledger.json") -Raw | ConvertFrom-Json
Assert-IT ($storageLedger.free_bytes_before -is [long] -or $storageLedger.free_bytes_before -is [int] -or $storageLedger.free_bytes_before -is [decimal]) "storage ledger records numeric preflight free bytes"
Assert-IT ($storageLedger.free_bytes_after -gt 0 -and $storageLedger.working_set_cap_bytes -gt 0) "storage ledger records post-run free space and configured cap"
Assert-IT (Test-Path -LiteralPath (Join-Path $batch "clock_maps.jsonl")) "source clock map emitted"
Assert-IT (Test-Path -LiteralPath (Join-Path $batch "chunk_candidates.jsonl")) "5/10/20/40/80 virtual duration candidates emitted"
$labelFiles = @(Get-ChildItem -LiteralPath (Join-Path $batch "labels") -Filter "*.json" -File)
Assert-IT ($labelFiles.Count -eq $summary.chunks_created) "one provenance/label JSON record emitted per physical chunk"
foreach ($labelFile in $labelFiles) {
    $labelRecord = Get-Content -LiteralPath $labelFile.FullName -Raw | ConvertFrom-Json
    Assert-IT ($labelRecord.source_id -eq "OW2-IT-SYNTHETIC-001" -and $labelRecord.source_clock.boundary_alignment -eq "KEYFRAME_ALIGNED_APPROXIMATE") "label record carries source identity and honest boundary status"
}
Assert-IT ($summary.drive_backup_status -eq "CHUNKS_LABELS_AND_MANIFESTS_VERIFIED") "chunk, label, and manifest backup verified by rclone check"
$finalWork = Get-Content -LiteralPath (Join-Path $batch "work_remaining_final.json") -Raw | ConvertFrom-Json
Assert-IT ($finalWork.drive_backup_status -eq "CHUNKS_LABELS_AND_MANIFESTS_VERIFIED" -and $finalWork.frame_index -eq "NOT_BUILT") "final remaining-work report reflects verified backup and preserves frame-index blocker"

$remoteBatch = Join-Path $backupRoot ([string]$batchManifest.batch_id)
function Assert-TreeEqual([string]$LocalRoot,[string]$BackupRoot,[string]$Name) {
    $localFiles = @(Get-ChildItem -LiteralPath $LocalRoot -Recurse -File)
    $backupFiles = @(Get-ChildItem -LiteralPath $BackupRoot -Recurse -File)
    Assert-IT ($localFiles.Count -gt 0 -and $localFiles.Count -eq $backupFiles.Count) "$Name backup file count matches"
    foreach ($localFile in $localFiles) {
        $relative = $localFile.FullName.Substring($LocalRoot.TrimEnd([IO.Path]::DirectorySeparatorChar).Length).TrimStart([IO.Path]::DirectorySeparatorChar)
        $backupFile = Join-Path $BackupRoot $relative
        Assert-IT (Test-Path -LiteralPath $backupFile -PathType Leaf) "$Name backup contains $relative"
        Assert-IT ((Get-Sha256 $localFile.FullName) -eq (Get-Sha256 $backupFile)) "$Name backup SHA-256 matches for $relative"
    }
}
Assert-TreeEqual (Join-Path $batch "chunks") (Join-Path $remoteBatch "chunks") "chunks"
Assert-TreeEqual (Join-Path $batch "labels") (Join-Path $remoteBatch "labels") "labels"
Assert-TreeEqual (Join-Path $batch "manifests") (Join-Path $remoteBatch "manifests") "manifests"

$cached = @(Get-ChildItem -LiteralPath (Join-Path $pipelineRoot "download-cache") -File)
Assert-IT ($cached.Count -eq 1 -and (Get-Sha256 $cached[0].FullName) -eq $sourceHash) "download cache content SHA-256 matches synthetic source"

Write-Host ""
Write-Host "INTEGRATION_TEST_PASS"
Write-Host ("Pipeline self-test output: " + ($selfOutput -join " "))
Write-Host ("Integrated run output: " + ($runOutput -join " "))
Write-Host ("Batch ID: " + $batchManifest.batch_id)
Write-Host ("Chunks: " + $summary.chunks_created)
Write-Host ("Downloaded bytes: " + $summary.media_bytes_downloaded)
Write-Host ("Backup status: " + $summary.drive_backup_status)
Write-Host "All media and authority data in this run were synthetic. No network request was made."
if (-not $KeepArtifacts) {
    Remove-Item -LiteralPath $testRoot -Recurse -Force
} else {
    Write-Host ("Artifacts retained at: " + $testRoot)
}
