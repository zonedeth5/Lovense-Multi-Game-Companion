[CmdletBinding()]
param(
    [string]$CatalogPath,
    [string]$InputManifest,
    [string]$OutputRoot = ".\ow2-video-ingestion-output",
    [string]$DriveRemotePath,
    [ValidateSet(5,10,20,40,80)][int]$ChunkSeconds = 20,
    [ValidateRange(1,50)][int]$MaxWorkingGB = 50,
    [switch]$Materialize,
    [switch]$SelfTest
)
# PowerShell 5.1 single-file candidate orchestrator. NONCANONICAL.
# Public URLs are references, not rights. No scraping, cookies, browser sessions, or stream extraction.
# Dependencies for -Materialize: ffmpeg, ffprobe, aria2c, rclone on PATH; rclone must be configured for the user-approved Drive folder.
# Catalog-only: -CatalogPath <catalog.md> -OutputRoot <folder> (creates reference-only template + work-remaining report).
# Process: -InputManifest <approved.json> -Materialize -DriveRemotePath <configuredRemote:folder> -OutputRoot <folder>.
# ChunkSeconds selects one experimental physical pass; the 5/10/20/40/80 sweep is also emitted as virtual PTS plans.
$ErrorActionPreference = "Stop"
$script:Version = "0.1.0-candidate"
$script:Sweep = @(5,10,20,40,80)
$script:DeniedHosts = @("youtube.com","youtu.be","googlevideo.com","youtube-nocookie.com","twitch.tv","ttvnw.net","vimeo.com","player.vimeo.com","tiktok.com","facebook.com","fb.watch","instagram.com")
$script:Assertions = 0

function Assert-True([bool]$Condition,[string]$Message) {
    $script:Assertions++
    if (-not $Condition) { throw "SELFTEST_FAIL: $Message" }
}
function Get-TextSha256([string]$Text) {
    $sha=[Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($Text)))).Replace("-","").ToLowerInvariant() }
    finally { $sha.Dispose() }
}
function Get-FileSha256([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Get-SafeToken([string]$Value) {
    $v=[regex]::Replace([string]$Value,"[^A-Za-z0-9._-]","_")
    if ([string]::IsNullOrWhiteSpace($v)) { throw "Stable non-empty source_id required." }
    return $v
}
function Test-AuthorizedSource($Source) {
    $why=New-Object System.Collections.Generic.List[string]
    if ([string]$Source.authority_status -ne "AUTHORIZED") { $why.Add("AUTHORITY_NOT_AUTHORIZED") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.authority_evidence_ref)) { $why.Add("AUTHORITY_EVIDENCE_MISSING") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.source_owner)) { $why.Add("SOURCE_OWNER_MISSING") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.authority_basis)) { $why.Add("AUTHORITY_BASIS_MISSING") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.authority_reviewed_by) -or [string]::IsNullOrWhiteSpace([string]$Source.authority_reviewed_at_utc)) { $why.Add("HUMAN_AUTHORITY_REVIEW_MISSING") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.authority_evidence_path) -or -not (Test-Path -LiteralPath ([string]$Source.authority_evidence_path) -PathType Leaf)) { $why.Add("AUTHORITY_EVIDENCE_FILE_MISSING") }
    elseif ((Get-FileSha256 ([string]$Source.authority_evidence_path)) -ne ([string]$Source.authority_evidence_sha256).ToLowerInvariant()) { $why.Add("AUTHORITY_EVIDENCE_HASH_MISMATCH") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.permitted_purpose)) { $why.Add("PERMITTED_PURPOSE_MISSING") }
    if ([string]::IsNullOrWhiteSpace([string]$Source.retention_policy_ref)) { $why.Add("RETENTION_POLICY_MISSING") }
    if ([string]$Source.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") {
        if ([string]::IsNullOrWhiteSpace([string]$Source.local_file)) { $why.Add("LOCAL_FILE_MISSING") }
        elseif (-not (Test-Path -LiteralPath ([string]$Source.local_file) -PathType Leaf)) { $why.Add("LOCAL_FILE_NOT_FOUND") }
    } elseif ([string]$Source.acquisition_method -eq "OWNER_SUPPLIED_DIRECT_FILE_URL") {
        try {
            $u=[Uri]([string]$Source.direct_file_url)
            if ($u.Scheme -ne "https") { $why.Add("HTTPS_REQUIRED") }
            foreach ($h in $script:DeniedHosts) {
                if ($u.Host -eq $h -or $u.Host.EndsWith("."+$h,[StringComparison]::OrdinalIgnoreCase)) { $why.Add("PLATFORM_MEDIA_URL_NOT_SUPPORTED"); break }
            }
            if ($u.AbsolutePath -match '(?i)\.(m3u8|mpd)$') { $why.Add("STREAM_MANIFEST_NOT_SUPPORTED") }
            if ([long]$Source.expected_bytes -le 0) { $why.Add("EXPECTED_BYTES_REQUIRED_FOR_REMOTE_FILE") }
            if ($u.AbsolutePath -notmatch '(?i)\.(mp4|mkv|mov|webm|avi)$') { $why.Add("DIRECT_MEDIA_FILE_EXTENSION_REQUIRED") }
        } catch { $why.Add("DIRECT_FILE_URL_INVALID") }
    } else { $why.Add("ACQUISITION_METHOD_NOT_SUPPORTED") }
    return [pscustomobject]@{Eligible=($why.Count -eq 0);Reasons=@($why.ToArray())}
}
function Get-CatalogRows([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Catalog not found: $Path" }
    $rows=New-Object System.Collections.Generic.List[object]
    $headers=@()
    foreach ($line in [IO.File]::ReadAllLines((Resolve-Path -LiteralPath $Path).Path)) {
        if ($line -match '^\|\s*ID\s*\|') {
            $headers=@($line.Trim().Trim("|").Split("|") | ForEach-Object {$_.Trim()})
            continue
        }
        if ($line -notmatch '^\|\s*(OWV-\d+)\s*\|') { continue }
        $p=@($line.Trim().Trim("|").Split("|") | ForEach-Object {$_.Trim()})
        if ($p.Count -lt 3) { continue }
        $fields=@{}
        for ($i=0; $i -lt [Math]::Min($headers.Count,$p.Count); $i++) { $fields[$headers[$i].ToLowerInvariant()]=$p[$i] }
        $url=$null; $headerAligned=$true
        if ($fields.ContainsKey("url") -and $fields["url"] -match '^https?://') { $url=$fields["url"] }
        else { $headerAligned=$false; foreach ($field in $p) { if ($field -match '^https?://') { $url=$field; break } } }
        if (-not $url -or $url -notmatch '^https?://') { continue }
        $title=if($fields.ContainsKey("title")){$fields["title"]}elseif($fields.ContainsKey("video")){$fields["video"]}else{$p[1]}
        $creator=if($headerAligned -and $fields.ContainsKey("creator/source")){$fields["creator/source"]}elseif($headerAligned -and $fields.ContainsKey("creator / player")){$fields["creator / player"]}elseif($headerAligned -and $fields.ContainsKey("creator")){$fields["creator"]}else{$null}
        $signal=if($headerAligned -and $fields.ContainsKey("signal")){$fields["signal"]}elseif($headerAligned -and $fields.ContainsKey("research tags")){$fields["research tags"]}else{$null}
        $uploadDate=if($headerAligned -and $fields.ContainsKey("published")){$fields["published"]}elseif($headerAligned -and $fields.ContainsKey("published / linked")){$fields["published / linked"]}elseif($headerAligned -and $fields.ContainsKey("uploaded")){$fields["uploaded"]}else{$null}
        if (-not $uploadDate -or $uploadDate -notmatch '^\d{4}-\d{2}-\d{2}
        $host=([Uri]$url).Host
        $rows.Add([ordered]@{
            source_id=$p[0]; title=$title; creator_or_source=$creator; signal=$signal
            reference_url=$url; platform_host=$host; catalog_verification=$verification
            catalog_evidence=$catalogEvidence; catalog_headers=$headers; catalog_row_fields=$p; catalog_header_alignment=$headerAligned
            submitted_at_utc=[DateTime]::UtcNow.ToString("o")
            upload_date=$uploadDate; patch=$null; map=$null; mode=$null; rank=$null; composition=$null; role=$null; hero=$null
            creator_group_id=$null; match_group_id=$null; events=@()
            authority_status="UNKNOWN"; authority_evidence_ref=$null; authority_evidence_path=$null; authority_evidence_sha256=$null
            source_owner=$null; authority_basis=$null; authority_reviewed_by=$null; authority_reviewed_at_utc=$null
            permitted_purpose=$null; retention_policy_ref=$null; acquisition_method=$null; local_file=$null
            direct_file_url=$null; expected_bytes=$null; expected_sha256=$null
            note="REFERENCE_ONLY; PUBLIC_VISIBILITY_IS_NOT_ACQUISITION_PERMISSION"
        })
    }
    return @($rows.ToArray())
}
function Get-SourceProbe([string]$Ffprobe,[string]$Path) {
    $raw=& $Ffprobe @("-v","error","-select_streams","v:0","-show_streams","-show_format","-of","json",$Path) 2>&1
    if ($LASTEXITCODE -ne 0) { throw "ffprobe failed: $($raw -join ' ')" }
    $j=($raw -join [Environment]::NewLine) | ConvertFrom-Json
    if (-not $j.streams -or $null -eq $j.streams[0].start_pts -or $null -eq $j.streams[0].duration_ts) { throw "Missing video stream/start_pts/duration_ts; refusing to invent clock data." }
    $tb=([string]$j.streams[0].time_base).Split("/")
    if ($tb.Count -ne 2 -or [long]$tb[0] -le 0 -or [long]$tb[1] -le 0) { throw "Invalid source rational time_base." }
    return [pscustomobject]@{Json=$j;RawSha256=(Get-TextSha256 ($raw -join [Environment]::NewLine));Stream=$j.streams[0];Start=[long]$j.streams[0].start_pts;Duration=[long]$j.streams[0].duration_ts;End=([long]$j.streams[0].start_pts+[long]$j.streams[0].duration_ts);Num=[long]$tb[0];Den=[long]$tb[1]}
}
function New-VirtualChunkPlan([long]$StartPts,[long]$EndPts,[long]$Num,[long]$Den,[int]$Seconds) {
    if ($EndPts -le $StartPts -or $Num -le 0 -or $Den -le 0) { throw "Invalid PTS range/timebase." }
    $ticks=[long][Math]::Floor(([decimal]$Seconds*[decimal]$Den)/[decimal]$Num)
    if ($ticks -lt 1) { throw "Chunk duration below one source tick." }
    $out=New-Object System.Collections.Generic.List[object]; $i=0; $cur=$StartPts
    while ($cur -lt $EndPts) {
        $n=[long][Math]::Min([decimal]$EndPts,([decimal]$cur+[decimal]$ticks))
        if ($n -le $cur) { throw "Non-advancing PTS boundary." }
        $key="$StartPts|$EndPts|$Num/$Den|$Seconds|$cur|$n"
        $out.Add([pscustomobject]@{chunk_index=$i;chunk_id=(Get-TextSha256 $key);ownership_start_pts=$cur;ownership_end_pts_exclusive=$n;ownership_interval="[$cur,$n)";duration_seconds_exact=([decimal]($n-$cur)*$Num/$Den).ToString([Globalization.CultureInfo]::InvariantCulture);boundary_status="PLANNED_ONLY_FRAME_SNAP_NOT_ESTABLISHED";overlap_owner=$false})
        $cur=$n; $i++
    }
    return @($out.ToArray())
}
function Invoke-External([string]$Exe,[string[]]$Args,[string]$Purpose) {
    $o=& $Exe @Args 2>&1
    if ($LASTEXITCODE -ne 0) { throw "$Purpose failed (exit $LASTEXITCODE): $($o -join ' ')" }
    return @($o)
}
function Write-JsonAtomic($Object,[string]$Path) {
    if (Test-Path -LiteralPath $Path) { throw "Refusing to overwrite existing artifact: $Path" }
    $tmp=$Path+".tmp-"+[Guid]::NewGuid().ToString("N")
    [IO.File]::WriteAllText($tmp,(ConvertTo-Json -InputObject $Object -Depth 60),(New-Object System.Text.UTF8Encoding($false)))
    Move-Item -LiteralPath $tmp -Destination $Path
}
function Get-DiskFreeBytes([string]$Path) {
    $root=[IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Path))
    return [long](Get-PSDrive -Name $root.Substring(0,1)).Free
}
function Invoke-SelfTest {
    $script:Assertions=0
    $p=@(New-VirtualChunkPlan 0 20000 1 1000 5)
    Assert-True ($p.Count -eq 4) "20 seconds at 5-second intervals produces four chunks"
    Assert-True ($p[0].ownership_interval -eq "[0,5000)") "half-open first range"
    Assert-True ($p[3].ownership_interval -eq "[15000,20000)") "terminal range"
    $e=[pscustomobject]@{start_pts=4700;end_pts=5600}
    $cross=@($p | Where-Object {$e.start_pts -lt $_.ownership_end_pts_exclusive -and $e.end_pts -gt $_.ownership_start_pts})
    Assert-True ($cross.Count -eq 2) "one event may reference both chunks it overlaps"
    $edge=[pscustomobject]@{start_pts=5000;end_pts=5100}
    $edgeMatches=@($p | Where-Object {$edge.start_pts -lt $_.ownership_end_pts_exclusive -and $edge.end_pts -gt $_.ownership_start_pts})
    Assert-True ($edgeMatches.Count -eq 1 -and $edgeMatches[0].chunk_index -eq 1) "half-open boundary belongs to exactly the next chunk"
    Assert-True ($p[0].chunk_id -eq (New-VirtualChunkPlan 0 20000 1 1000 5)[0].chunk_id) "deterministic chunk identity"
    $unknown=[pscustomobject]@{authority_status="UNKNOWN";acquisition_method=$null}
    Assert-True (-not (Test-AuthorizedSource $unknown).Eligible) "unknown rights fail closed"
    $evidence=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllText($evidence,"SYNTHETIC AUTHORITY EVIDENCE")
        $evidenceHash=Get-FileSha256 $evidence
        $base=@{authority_status="AUTHORIZED";authority_evidence_ref="SYNTHETIC-REF";authority_evidence_path=$evidence;authority_evidence_sha256=$evidenceHash;source_owner="SYNTHETIC_OWNER";authority_basis="SYNTHETIC_TEST_ONLY";authority_reviewed_by="SYNTHETIC_REVIEWER";authority_reviewed_at_utc="2026-01-01T00:00:00Z";permitted_purpose="offline synthetic test";retention_policy_ref="synthetic-retention"}
        $yt=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://www.youtube.com/watch?v=x";expected_bytes=100})
        $g=Test-AuthorizedSource $yt
        Assert-True (-not $g.Eligible -and $g.Reasons -contains "PLATFORM_MEDIA_URL_NOT_SUPPORTED") "YouTube reference is not a direct file download"
        $ok=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $ok).Eligible) "owner-supplied direct file with hashed evidence and human review can pass preflight"
        $badHash=[pscustomobject]($base + @{authority_evidence_sha256=("0"*64);acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $badHash).Reasons -contains "AUTHORITY_EVIDENCE_HASH_MISMATCH") "authority evidence hash mismatch blocks source"
        $noRetention=[pscustomobject]($base + @{retention_policy_ref=$null;acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $noRetention).Reasons -contains "RETENTION_POLICY_MISSING") "missing retention policy blocks source"
    } finally { [IO.File]::Delete($evidence) }
    Assert-True ((Get-TextSha256 "abc").Length -eq 64) "SHA-256 output length"
    $catalogTemp=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllLines($catalogTemp,@("| OWV-T1 | First title | Creator A | Coaching | https://media.example.org/a.mp4 | VERIFIED |","| OWV-T2 | Second title | Creator B | 2026-01-02 | https://media.example.org/b.mp4 | Signal text | Source note |"))
        $catalogRows=@(Get-CatalogRows $catalogTemp)
        Assert-True ($catalogRows.Count -eq 2) "catalog parser must accept multiple table layouts"
        Assert-True ($catalogRows[1].reference_url -eq "https://media.example.org/b.mp4") "catalog parser locates URL regardless of column position"
        Assert-True ($catalogRows[1].catalog_verification -eq "STATUS_NOT_EXPLICIT") "catalog parser does not infer verification status"
    } finally { [IO.File]::Delete($catalogTemp) }
    Write-Output ("PASS: {0} synthetic assertions" -f $script:Assertions)
}
if ($SelfTest) { Invoke-SelfTest; return }

if ($CatalogPath) {
    $rows=Get-CatalogRows $CatalogPath
    $out=[IO.Path]::GetFullPath($OutputRoot)
    if (-not (Test-Path -LiteralPath $out)) { New-Item -ItemType Directory -Path $out -Force | Out-Null }
    $target=Join-Path $out ("acquisition_intake_template_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json")
    Write-JsonAtomic ([ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";rights_state="UNKNOWN_DEFERRED";generated_at_utc=[DateTime]::UtcNow.ToString("o");source_count=$rows.Count;sources=$rows}) $target
    $remaining=[ordered]@{report_version="0.1.0-candidate";catalog_sources=$rows.Count;authority_unknown=$rows.Count;eligible_media_sources=0;media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";rights_review="REQUIRED_PER_SOURCE";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";next_blockers=@("Source-specific owner permission and purpose evidence","Creator/owner-exported local media or permitted direct-file delivery","Retention policy and review","FFmpeg/ffprobe/aria2c/rclone installation and Drive remote/folder configuration","Windows PowerShell 5.1 test evidence","Frame-index/PTS-boundary validation","Human semantic annotation and adjudication","Chunk-duration and decoder benchmarking")}
    Write-JsonAtomic $remaining (Join-Path $out ("pipeline_work_remaining_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json"))
    Write-Output ("Catalog rows: {0}; reference-only template: {1}" -f $rows.Count,$target)
    Write-Output "No media bytes accessed. Every catalog item remains blocked until source-specific authority evidence is supplied."
    return
}
if (-not $InputManifest -or -not (Test-Path -LiteralPath $InputManifest -PathType Leaf)) { throw "Provide -CatalogPath or a valid -InputManifest." }
$m=Get-Content -LiteralPath $InputManifest -Raw | ConvertFrom-Json
if (-not $m.sources -or $m.sources.Count -lt 1) { throw "Input manifest requires a non-empty sources array." }
$outRoot=[IO.Path]::GetFullPath($OutputRoot)
if (-not (Test-Path -LiteralPath $outRoot)) { New-Item -ItemType Directory -Path $outRoot -Force | Out-Null }
$batchHash=Get-TextSha256 ((Get-FileSha256 $InputManifest)+"|"+$ChunkSeconds+"|"+$script:Version)
$batchId="OW2B-"+$batchHash.Substring(0,16)
$batch=Join-Path $outRoot ($batchId+"-"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ"))
if (Test-Path -LiteralPath $batch) { throw "Append-only batch path already exists: $batch" }
New-Item -ItemType Directory -Path $batch | Out-Null
$srcDir=Join-Path $batch "sources"; $chunkDir=Join-Path $batch "chunks"; $labelDir=Join-Path $batch "labels"; $manifestDir=Join-Path $batch "manifests"
$resumeDir=Join-Path $outRoot "download-cache"
New-Item -ItemType Directory -Path $srcDir,$chunkDir,$labelDir,$manifestDir,$resumeDir -Force | Out-Null
$metadataFields=@("upload_date","patch","map","mode","rank","composition","role","hero","creator_group_id","match_group_id")
$metadataGaps=[ordered]@{}
foreach ($field in $metadataFields) { $metadataGaps[$field]=@($m.sources | Where-Object {[string]::IsNullOrWhiteSpace([string]$_.$field)}).Count }
$summary=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;created_at_utc=[DateTime]::UtcNow.ToString("o");chunk_seconds_experimental=$ChunkSeconds;chunk_seconds_status="EXPERIMENTAL_BASELINE_NOT_WINNER";candidate_duration_sweep_seconds=$script:Sweep;metadata_gaps=$metadataGaps;max_working_bytes=([long]$MaxWorkingGB*1GB);sources_declared=$m.sources.Count;sources_blocked=0;sources_processed=0;chunks_created=0;semantic_labels_pending=0;media_bytes_downloaded=0;source_bytes_read=0;chunk_bytes_written=0;drive_backup_status="NOT_RUN";issues=(New-Object System.Collections.Generic.List[object])}
$sourceRecords=New-Object System.Collections.Generic.List[object]; $chunkRecords=New-Object System.Collections.Generic.List[object]; $probeRecords=New-Object System.Collections.Generic.List[object]; $clockMaps=New-Object System.Collections.Generic.List[object]; $chunkCandidates=New-Object System.Collections.Generic.List[object]
$eligibleBytes=[long]0
foreach ($s in $m.sources) {
    $g=Test-AuthorizedSource $s
    if (-not $g.Eligible) {
        $summary.sources_blocked++
        $summary.issues.Add([pscustomobject]@{source_id=$s.source_id;status="BLOCKED";reasons=$g.Reasons})
        $sourceRecords.Add([pscustomobject]@{source_id=$s.source_id;reference_url=$s.reference_url;authority_status=$s.authority_status;media_probe_status="NOT_ELIGIBLE";block_reasons=$g.Reasons})
    } elseif ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $eligibleBytes+=(Get-Item -LiteralPath $s.local_file).Length }
    else { $eligibleBytes+=[long]$s.expected_bytes }
}
$existingCache=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
$estimate=[decimal]$eligibleBytes*2+[decimal]$existingCache.Sum+512MB
if ($estimate -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Estimated source+chunk working set exceeds configured 50-GB ceiling." }
if ($Materialize) {
    if ([string]::IsNullOrWhiteSpace($DriveRemotePath)) { throw "-DriveRemotePath is mandatory; chunk backup is required." }
    foreach ($t in @("ffmpeg","ffprobe","aria2c","rclone")) { if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { throw "Missing required executable: $t" } }
    if ((Get-DiskFreeBytes $outRoot) -lt $estimate) { throw "Insufficient local free space for estimated working set." }
    $ffmpeg=(Get-Command ffmpeg).Source; $ffprobe=(Get-Command ffprobe).Source; $aria2=(Get-Command aria2c).Source; $rclone=(Get-Command rclone).Source

    foreach ($s in $m.sources) {
        if (-not (Test-AuthorizedSource $s).Eligible) { continue }
        $id=Get-SafeToken ([string]$s.source_id)
        if ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $media=(Resolve-Path -LiteralPath $s.local_file).Path }
        else {
            $ext=[IO.Path]::GetExtension(([Uri]$s.direct_file_url).AbsolutePath)
            $urlKey=(Get-TextSha256 ([string]$s.direct_file_url)).Substring(0,12)
            $media=Join-Path $resumeDir ($id+"-"+$urlKey+$ext)
            $needsDownload=(-not (Test-Path -LiteralPath $media -PathType Leaf))
            if (Test-Path -LiteralPath $media -PathType Leaf) {
                if ((Get-Item -LiteralPath $media).Length -eq [long]$s.expected_bytes) { $needsDownload=$false }
                elseif (Test-Path -LiteralPath ($media+".aria2") -PathType Leaf) { $needsDownload=$true }
                else { throw "Existing partial cache file has no aria2 resume control file; manual review required: $id" }
            }
            if ($needsDownload) {
                Invoke-External $aria2 @("--continue=true","--max-connection-per-server=1","--split=1","--max-tries=5","--retry-wait=5","--file-allocation=none","--allow-overwrite=false","--auto-file-renaming=false","--max-redirect=0","--dir=$resumeDir","--out=$([IO.Path]::GetFileName($media))",[string]$s.direct_file_url) "Authorized direct-file download" | Out-Null
            }
            $downloadedSize=(Get-Item -LiteralPath $media).Length
            if ($downloadedSize -ne [long]$s.expected_bytes) { throw "Downloaded byte count differs from expected_bytes for $id; partial object retained in resume cache." }
            $summary.media_bytes_downloaded+=$downloadedSize
        }
        $size=(Get-Item -LiteralPath $media).Length
        if (([decimal]$summary.source_bytes_read+[decimal]$size)*2+512MB -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Actual downloaded bytes exceed the working-set estimate/cap; stopping before probe/chunk." }
        $hash=Get-FileSha256 $media
        if ($s.expected_sha256 -and $hash -ne ([string]$s.expected_sha256).ToLowerInvariant()) { throw "SHA-256 mismatch: $id" }
        $summary.source_bytes_read+=$size
        $probe=Get-SourceProbe $ffprobe $media
        $probeRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;probe_tool="ffprobe";probe_raw_sha256=$probe.RawSha256;stream_index=[int]$probe.Stream.index;codec=$probe.Stream.codec_name;container=$probe.Json.format.format_name})
        $clockMaps.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;stream_index=[int]$probe.Stream.index;start_pts=$probe.Start;end_pts_exclusive=$probe.End;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_status="SOURCE_PTS_AND_RATIONAL_TIMEBASE_CAPTURED";frame_index_status="NOT_BUILT";frame_count="UNKNOWN"})
        $plans=[ordered]@{}
        foreach ($d in $script:Sweep) {
            $plans[[string]$d]=@(New-VirtualChunkPlan $probe.Start $probe.End $probe.Num $probe.Den $d)
            foreach ($candidate in $plans[[string]$d]) { $chunkCandidates.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;target_duration_seconds=$d;chunk_id=$candidate.chunk_id;ownership_start_pts=$candidate.ownership_start_pts;ownership_end_pts_exclusive=$candidate.ownership_end_pts_exclusive;timebase_num=$probe.Num;timebase_den=$probe.Den;boundary_status=$candidate.boundary_status}) }
        }
        $oneDir=Join-Path $chunkDir $id; New-Item -ItemType Directory -Path $oneDir | Out-Null
        $csv=Join-Path $oneDir "segments.csv"; $sourceExtension=[IO.Path]::GetExtension($media)
        if ([string]::IsNullOrWhiteSpace($sourceExtension)) { throw "Source extension is required for container-preserving segmentation." }
        $pattern=Join-Path $oneDir ("chunk_%06d"+$sourceExtension)
        Invoke-External $ffmpeg @("-hide_banner","-y","-i",$media,"-map","0:v:0","-map","0:a?","-c","copy","-f","segment","-segment_time","$ChunkSeconds","-segment_list",$csv,"-segment_list_type","csv","-reset_timestamps","0",$pattern) "FFmpeg segmentation" | Out-Null
        if (-not (Test-Path -LiteralPath $csv -PathType Leaf)) { throw "FFmpeg segment list missing: $id" }
        $rows=@([IO.File]::ReadAllLines($csv) | Where-Object {-not [string]::IsNullOrWhiteSpace($_)} | ConvertFrom-Csv -Header @("start_seconds","end_seconds","file_name"))
        foreach ($row in $rows) {
            $clip=[string]$row.file_name
            if (-not [IO.Path]::IsPathRooted($clip)) { $clip=Join-Path $oneDir $clip }
            if (-not (Test-Path -LiteralPath $clip -PathType Leaf)) { throw "Chunk file missing: $clip" }
            $cp=Get-SourceProbe $ffprobe $clip
            $timebaseSame=($cp.Num -eq $probe.Num -and $cp.Den -eq $probe.Den)
            $csvStart=[decimal]::Parse([string]$row.start_seconds,[Globalization.CultureInfo]::InvariantCulture)
            $ptsStartSeconds=([decimal]$cp.Start*[decimal]$cp.Num/[decimal]$cp.Den)
            $startDeltaTicks=[Math]::Abs(($ptsStartSeconds-$csvStart)*[decimal]$probe.Den/[decimal]$probe.Num)
            $same=($timebaseSame -and $startDeltaTicks -le 1.5)
            $sp=if ($same) {$cp.Start} else {$null}; $ep=if ($same) {$cp.End} else {$null}
            $chunkId=Get-TextSha256 ("$hash|$($probe.Stream.index)|$($probe.Num)/$($probe.Den)|$sp|$ep|$($row.start_seconds)|$($row.end_seconds)|$ChunkSeconds|$script:Version")
            $events=New-Object System.Collections.Generic.List[object]
            foreach ($e in @($s.events)) {
                if ($null -eq $e -or $null -eq $sp -or $null -eq $ep -or $null -eq $e.start_pts -or $null -eq $e.end_pts) { continue }
                if ([long]$e.timebase_num -ne $probe.Num -or [long]$e.timebase_den -ne $probe.Den) { continue }
                if ([long]$e.start_pts -lt $ep -and [long]$e.end_pts -gt $sp) {
                    $events.Add([pscustomobject]@{event_id=[string]$e.event_id;label=[string]$e.label;start_pts=[long]$e.start_pts;end_pts_exclusive=[long]$e.end_pts;review_status=if($e.review_status){[string]$e.review_status}else{"UNREVIEWED"};event_reference_role=if([long]$e.start_pts -ge [long]$sp -and [long]$e.start_pts -lt [long]$ep){"PRIMARY_OWNER_BY_EVENT_ONSET"}else{"CROSS_CHUNK_REFERENCE"};semantic_ground_truth=$false})
                }
            }
            $label=[ordered]@{
                label_record_version="0.1.0-candidate";source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;chunk_file=[IO.Path]::GetFileName($clip)
                source_metadata=[ordered]@{
                    game=if($s.game){$s.game}else{"Overwatch 2"};upload_date=$s.upload_date;upload_year=if([string]$s.upload_date -match "^(?<year>\d{4})-\d{2}-\d{2}"){[int]$Matches.year}else{"UNKNOWN"};patch=if($s.patch){$s.patch}else{"UNKNOWN"}
                    map=if($s.map){$s.map}else{"UNKNOWN"};mode=if($s.mode){$s.mode}else{"UNKNOWN"};rank=if($s.rank){$s.rank}else{"UNKNOWN"}
                    composition=if($s.composition){$s.composition}else{"UNKNOWN"};role=if($s.role){$s.role}else{"UNKNOWN"};hero=if($s.hero){$s.hero}else{"UNKNOWN"}
                    creator_group_id=if($s.creator_group_id){$s.creator_group_id}else{"UNKNOWN"};match_group_id=if($s.match_group_id){$s.match_group_id}else{"UNKNOWN"};review_sampling_priority=if(([string]$s.role).ToUpperInvariant() -eq "SUPPORT" -and ([string]$s.hero).ToUpperInvariant() -in @("MOIRA","KIRIKO")){"SUPPORT_MOIRA_KIRIKO"}elseif(([string]$s.role).ToUpperInvariant() -eq "SUPPORT"){"SUPPORT"}else{"STANDARD"};telemetry_2026_eligibility=if([string]$s.upload_date -match "^2026-\d{2}-\d{2}"){"ELIGIBLE_BY_UPLOAD_YEAR_ONLY"}elseif([string]$s.upload_date -match "^\d{4}-\d{2}-\d{2}"){"OUT_OF_2026_SCOPE"}else{"UNKNOWN_UPLOAD_DATE"}
                }
                source_clock=[ordered]@{stream_index=[int]$probe.Stream.index;timebase_num=$probe.Num;timebase_den=$probe.Den;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;clock_mapping=if($same){"PTS_TIMEBASE_AND_SEGMENT_START_MATCH; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};start_delta_ticks=$startDeltaTicks;frame_index_status="NOT_BUILT";expected_frame_count="UNKNOWN";ffmpeg_start_seconds=[string]$row.start_seconds;ffmpeg_end_seconds=[string]$row.end_seconds;boundary_alignment="KEYFRAME_ALIGNED_APPROXIMATE"}
                event_labels=@($events.ToArray());semantic_label_status=if($events.Count){"ANNOTATION_REVIEW_REQUIRED"}else{"NO_EVENT_ANNOTATIONS_HUMAN_REVIEW_REQUIRED"}
            }
            $labelPath=Join-Path $labelDir ($chunkId+".json")
            Write-JsonAtomic $label $labelPath
            $rec=[pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;job_id=(Get-TextSha256 ($chunkId+"|OW2_VIDEO_INGEST|worker-contract-0.1|ffmpeg-copy-segment"));chunk_relative_path=(Join-Path $id ([IO.Path]::GetFileName($clip)));chunk_bytes=(Get-Item -LiteralPath $clip).Length;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_mapping_status=if($same){"PTS_START_AND_TIMEBASE_MATCH_ONLY; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};event_ids=@($events | ForEach-Object {$_.event_id});label_relative_path=(Join-Path "labels" ($chunkId+".json"));candidate_chunk_counts=[ordered]@{"5"=$plans["5"].Count;"10"=$plans["10"].Count;"20"=$plans["20"].Count;"40"=$plans["40"].Count;"80"=$plans["80"].Count}}
            $chunkRecords.Add($rec); $summary.chunks_created++; $summary.chunk_bytes_written+=$rec.chunk_bytes; $summary.semantic_labels_pending+=$events.Count
        }
        $summary.sources_processed++
        $sourceRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;title=[string]$s.title;reference_url=[string]$s.reference_url;creator_or_source=[string]$s.creator_or_source;source_sha256=$hash;source_bytes=$size;authority_evidence_ref=[string]$s.authority_evidence_ref;authority_evidence_sha256=(Get-FileSha256 ([string]$s.authority_evidence_path));authority_review_status="USER_ATTESTED_NOT_INDEPENDENTLY_VERIFIED";source_owner=[string]$s.source_owner;authority_basis=[string]$s.authority_basis;authority_reviewed_by=[string]$s.authority_reviewed_by;authority_reviewed_at_utc=[string]$s.authority_reviewed_at_utc;permitted_purpose=[string]$s.permitted_purpose;retention_policy_ref=[string]$s.retention_policy_ref;probe_raw_sha256=$probe.RawSha256;probe=[ordered]@{container=$probe.Json.format.format_name;duration_seconds=$probe.Json.format.duration;codec=$probe.Stream.codec_name;width=$probe.Stream.width;height=$probe.Stream.height;timebase_num=$probe.Num;timebase_den=$probe.Den;start_pts=$probe.Start;duration_ts=$probe.Duration;end_pts_exclusive=$probe.End;avg_frame_rate=$probe.Stream.avg_frame_rate;r_frame_rate=$probe.Stream.r_frame_rate;frame_rate_semantics="DESCRIPTIVE_ONLY"};virtual_candidate_plans=$plans})
    }
    $jsonl=($chunkRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 30 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_manifest.jsonl"),$jsonl,(New-Object System.Text.UTF8Encoding($false)))
    $probeJsonl=($probeRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "probe_records.jsonl"),$probeJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $clockJsonl=($clockMaps | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "clock_maps.jsonl"),$clockJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $candidateJsonl=($chunkCandidates | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_candidates.jsonl"),$candidateJsonl,(New-Object System.Text.UTF8Encoding($false)))
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $diskAfter=Get-DiskFreeBytes $outRoot
    $cacheMeasure=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
    $storage=[ordered]@{free_bytes_before=$free;free_bytes_after=$diskAfter;source_bytes=$summary.source_bytes_read;downloaded_bytes=$summary.media_bytes_downloaded;chunk_bytes=$summary.chunk_bytes_written;resume_cache_bytes=[long]$cacheMeasure.Sum;working_set_cap_bytes=([long]$MaxWorkingGB*1GB);peak_working_bytes="NOT_MEASURED"}
    Write-JsonAtomic $storage (Join-Path $batch "storage_ledger.json")
    $batchManifest=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;chunk_seconds_materialized=$ChunkSeconds;duration_sweep_seconds=$script:Sweep;chunking_status="EXPERIMENTAL; NO_WINNER_ESTABLISHED";rights_gate="SOURCE_SPECIFIC_AUTHORITY_REQUIRED";created_at_utc=$summary.created_at_utc}
    Write-JsonAtomic $batchManifest (Join-Path $batch "batch_manifest.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;metadata_gaps=$metadataGaps;chunks_created=$summary.chunks_created;event_chunk_references_pending_review=$summary.semantic_labels_pending;frame_index="NOT_BUILT";frame_count="UNKNOWN";frame_level_labels="NOT_CREATED";human_semantic_adjudication="REQUIRED";event_truth="NOT_ESTABLISHED";chunk_duration_winner="NOT_ESTABLISHED";decoder_benchmark="NOT_RUN";p0_01_schema="0.3.0_DRAFT_NONCANONICAL; F01_F11_REMEDIATION_REQUIRED";rights="USER_ATTESTATION_AND_HASHED_EVIDENCE_CAPTURED; INDEPENDENT_AUTHORITY_NOT_VERIFIED";retention="REFERENCE_REQUIRED; AUTOMATED_DELETION_NOT_IMPLEMENTED";drive_backup="RCLONE_COPY_AND_CHECK_REQUIRED";next_work=@("Review authority and retention evidence per source","Validate source PTS mapping against a frame index and independent PyAV reference","Execute Stage-4 synthetic conformance vectors","Adjudicate event labels and uncertainty intervals","Benchmark 5/10/20/40/80 second virtual candidates and physical chunk boundaries","Resolve P0-01 F01-F11 and implement structural/raw-parser/semantic validation","Measure storage, throughput, RAM and boundary drift")}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    foreach ($name in @("batch_manifest.json","batch_summary.json","source_records.json","chunk_manifest.jsonl","chunk_candidates.jsonl","clock_maps.jsonl","probe_records.jsonl","storage_ledger.json","work_remaining.json")) { Copy-Item -LiteralPath (Join-Path $batch $name) -Destination $manifestDir }

    $remote=$DriveRemotePath.TrimEnd("/")+"/"+$batchId
    foreach ($pair in @(@($chunkDir,"chunks"),@($labelDir,"labels"))) {
        $dest=$remote+"/"+$pair[1]
        Invoke-External $rclone @("copy",$pair[0],$dest,"--checksum","--transfers=1") "Google Drive backup" | Out-Null
        Invoke-External $rclone @("check",$pair[0],$dest,"--one-way") "Google Drive backup verification" | Out-Null
    }
    $summary.drive_backup_status="CHUNKS_AND_LABELS_VERIFIED; MANIFESTS_PENDING"
    $summary.drive_remote_batch=$remote
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_after_chunk_backup.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_after_chunk_backup.json") -Destination $manifestDir
    $manifestRemote=$remote+"/manifests"
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive manifest backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive manifest verification" | Out-Null
    $summary.drive_backup_status="CHUNKS_LABELS_AND_MANIFESTS_VERIFIED"
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_final.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_final.json") -Destination $manifestDir
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive final summary backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive final summary verification" | Out-Null
    Write-Output ("COMPLETE: {0}; sources={1}; blocked={2}; chunks={3}; semantic labels pending={4}; Drive={5}" -f $batchId,$summary.sources_processed,$summary.sources_blocked,$summary.chunks_created,$summary.semantic_labels_pending,$remote)
} else {
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;blocked_sources=$summary.sources_blocked;eligible_sources=($m.sources.Count-$summary.sources_blocked);media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";metadata_gaps=$metadataGaps;rights="USER_ATTESTED_EVIDENCE_REQUIRED";frame_index="NOT_BUILT";chunk_duration_winner="NOT_ESTABLISHED";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";drive_backup="NOT_RUN";next_step="Complete source-specific authority/retention fields; configure tools and Drive remote; run -Materialize only for approved inputs."}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-Output ("PREFLIGHT ONLY: eligible={0}; blocked={1}; media bytes untouched; estimated working bytes={2:N0}" -f ($m.sources.Count-$summary.sources_blocked),$summary.sources_blocked,$estimate)
}
) { $uploadDate=$null; foreach ($field in $p) { if ($field -match '^\d{4}-\d{2}-\d{2}
        $host=([Uri]$url).Host
        $rows.Add([ordered]@{
            source_id=$p[0]; title=$title; creator_or_source=$creator; signal=$signal
            reference_url=$url; platform_host=$host; catalog_verification=$verification
            catalog_evidence=$catalogEvidence; catalog_headers=$headers; catalog_row_fields=$p
            submitted_at_utc=[DateTime]::UtcNow.ToString("o")
            upload_date=$uploadDate; patch=$null; map=$null; mode=$null; rank=$null; composition=$null; role=$null; hero=$null
            creator_group_id=$null; match_group_id=$null; events=@()
            authority_status="UNKNOWN"; authority_evidence_ref=$null; authority_evidence_path=$null; authority_evidence_sha256=$null
            source_owner=$null; authority_basis=$null; authority_reviewed_by=$null; authority_reviewed_at_utc=$null
            permitted_purpose=$null; retention_policy_ref=$null; acquisition_method=$null; local_file=$null
            direct_file_url=$null; expected_bytes=$null; expected_sha256=$null
            note="REFERENCE_ONLY; PUBLIC_VISIBILITY_IS_NOT_ACQUISITION_PERMISSION"
        })
    }
    return @($rows.ToArray())
}
function Get-SourceProbe([string]$Ffprobe,[string]$Path) {
    $raw=& $Ffprobe @("-v","error","-select_streams","v:0","-show_streams","-show_format","-of","json",$Path) 2>&1
    if ($LASTEXITCODE -ne 0) { throw "ffprobe failed: $($raw -join ' ')" }
    $j=($raw -join [Environment]::NewLine) | ConvertFrom-Json
    if (-not $j.streams -or $null -eq $j.streams[0].start_pts -or $null -eq $j.streams[0].duration_ts) { throw "Missing video stream/start_pts/duration_ts; refusing to invent clock data." }
    $tb=([string]$j.streams[0].time_base).Split("/")
    if ($tb.Count -ne 2 -or [long]$tb[0] -le 0 -or [long]$tb[1] -le 0) { throw "Invalid source rational time_base." }
    return [pscustomobject]@{Json=$j;RawSha256=(Get-TextSha256 ($raw -join [Environment]::NewLine));Stream=$j.streams[0];Start=[long]$j.streams[0].start_pts;Duration=[long]$j.streams[0].duration_ts;End=([long]$j.streams[0].start_pts+[long]$j.streams[0].duration_ts);Num=[long]$tb[0];Den=[long]$tb[1]}
}
function New-VirtualChunkPlan([long]$StartPts,[long]$EndPts,[long]$Num,[long]$Den,[int]$Seconds) {
    if ($EndPts -le $StartPts -or $Num -le 0 -or $Den -le 0) { throw "Invalid PTS range/timebase." }
    $ticks=[long][Math]::Floor(([decimal]$Seconds*[decimal]$Den)/[decimal]$Num)
    if ($ticks -lt 1) { throw "Chunk duration below one source tick." }
    $out=New-Object System.Collections.Generic.List[object]; $i=0; $cur=$StartPts
    while ($cur -lt $EndPts) {
        $n=[long][Math]::Min([decimal]$EndPts,([decimal]$cur+[decimal]$ticks))
        if ($n -le $cur) { throw "Non-advancing PTS boundary." }
        $key="$StartPts|$EndPts|$Num/$Den|$Seconds|$cur|$n"
        $out.Add([pscustomobject]@{chunk_index=$i;chunk_id=(Get-TextSha256 $key);ownership_start_pts=$cur;ownership_end_pts_exclusive=$n;ownership_interval="[$cur,$n)";duration_seconds_exact=([decimal]($n-$cur)*$Num/$Den).ToString([Globalization.CultureInfo]::InvariantCulture);boundary_status="PLANNED_ONLY_FRAME_SNAP_NOT_ESTABLISHED";overlap_owner=$false})
        $cur=$n; $i++
    }
    return @($out.ToArray())
}
function Invoke-External([string]$Exe,[string[]]$Args,[string]$Purpose) {
    $o=& $Exe @Args 2>&1
    if ($LASTEXITCODE -ne 0) { throw "$Purpose failed (exit $LASTEXITCODE): $($o -join ' ')" }
    return @($o)
}
function Write-JsonAtomic($Object,[string]$Path) {
    if (Test-Path -LiteralPath $Path) { throw "Refusing to overwrite existing artifact: $Path" }
    $tmp=$Path+".tmp-"+[Guid]::NewGuid().ToString("N")
    [IO.File]::WriteAllText($tmp,(ConvertTo-Json -InputObject $Object -Depth 60),(New-Object System.Text.UTF8Encoding($false)))
    Move-Item -LiteralPath $tmp -Destination $Path
}
function Get-DiskFreeBytes([string]$Path) {
    $root=[IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Path))
    return [long](Get-PSDrive -Name $root.Substring(0,1)).Free
}
function Invoke-SelfTest {
    $script:Assertions=0
    $p=@(New-VirtualChunkPlan 0 20000 1 1000 5)
    Assert-True ($p.Count -eq 4) "20 seconds at 5-second intervals produces four chunks"
    Assert-True ($p[0].ownership_interval -eq "[0,5000)") "half-open first range"
    Assert-True ($p[3].ownership_interval -eq "[15000,20000)") "terminal range"
    $e=[pscustomobject]@{start_pts=4700;end_pts=5600}
    $cross=@($p | Where-Object {$e.start_pts -lt $_.ownership_end_pts_exclusive -and $e.end_pts -gt $_.ownership_start_pts})
    Assert-True ($cross.Count -eq 2) "one event may reference both chunks it overlaps"
    $edge=[pscustomobject]@{start_pts=5000;end_pts=5100}
    $edgeMatches=@($p | Where-Object {$edge.start_pts -lt $_.ownership_end_pts_exclusive -and $edge.end_pts -gt $_.ownership_start_pts})
    Assert-True ($edgeMatches.Count -eq 1 -and $edgeMatches[0].chunk_index -eq 1) "half-open boundary belongs to exactly the next chunk"
    Assert-True ($p[0].chunk_id -eq (New-VirtualChunkPlan 0 20000 1 1000 5)[0].chunk_id) "deterministic chunk identity"
    $unknown=[pscustomobject]@{authority_status="UNKNOWN";acquisition_method=$null}
    Assert-True (-not (Test-AuthorizedSource $unknown).Eligible) "unknown rights fail closed"
    $evidence=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllText($evidence,"SYNTHETIC AUTHORITY EVIDENCE")
        $evidenceHash=Get-FileSha256 $evidence
        $base=@{authority_status="AUTHORIZED";authority_evidence_ref="SYNTHETIC-REF";authority_evidence_path=$evidence;authority_evidence_sha256=$evidenceHash;source_owner="SYNTHETIC_OWNER";authority_basis="SYNTHETIC_TEST_ONLY";authority_reviewed_by="SYNTHETIC_REVIEWER";authority_reviewed_at_utc="2026-01-01T00:00:00Z";permitted_purpose="offline synthetic test";retention_policy_ref="synthetic-retention"}
        $yt=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://www.youtube.com/watch?v=x";expected_bytes=100})
        $g=Test-AuthorizedSource $yt
        Assert-True (-not $g.Eligible -and $g.Reasons -contains "PLATFORM_MEDIA_URL_NOT_SUPPORTED") "YouTube reference is not a direct file download"
        $ok=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $ok).Eligible) "owner-supplied direct file with hashed evidence and human review can pass preflight"
        $badHash=[pscustomobject]($base + @{authority_evidence_sha256=("0"*64);acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $badHash).Reasons -contains "AUTHORITY_EVIDENCE_HASH_MISMATCH") "authority evidence hash mismatch blocks source"
        $noRetention=[pscustomobject]($base + @{retention_policy_ref=$null;acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $noRetention).Reasons -contains "RETENTION_POLICY_MISSING") "missing retention policy blocks source"
    } finally { [IO.File]::Delete($evidence) }
    Assert-True ((Get-TextSha256 "abc").Length -eq 64) "SHA-256 output length"
    $catalogTemp=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllLines($catalogTemp,@("| OWV-T1 | First title | Creator A | Coaching | https://media.example.org/a.mp4 | VERIFIED |","| OWV-T2 | Second title | Creator B | 2026-01-02 | https://media.example.org/b.mp4 | Signal text | Source note |"))
        $catalogRows=@(Get-CatalogRows $catalogTemp)
        Assert-True ($catalogRows.Count -eq 2) "catalog parser must accept multiple table layouts"
        Assert-True ($catalogRows[1].reference_url -eq "https://media.example.org/b.mp4") "catalog parser locates URL regardless of column position"
        Assert-True ($catalogRows[1].catalog_verification -eq "STATUS_NOT_EXPLICIT") "catalog parser does not infer verification status"
    } finally { [IO.File]::Delete($catalogTemp) }
    Write-Output ("PASS: {0} synthetic assertions" -f $script:Assertions)
}
if ($SelfTest) { Invoke-SelfTest; return }

if ($CatalogPath) {
    $rows=Get-CatalogRows $CatalogPath
    $out=[IO.Path]::GetFullPath($OutputRoot)
    if (-not (Test-Path -LiteralPath $out)) { New-Item -ItemType Directory -Path $out -Force | Out-Null }
    $target=Join-Path $out ("acquisition_intake_template_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json")
    Write-JsonAtomic ([ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";rights_state="UNKNOWN_DEFERRED";generated_at_utc=[DateTime]::UtcNow.ToString("o");source_count=$rows.Count;sources=$rows}) $target
    $remaining=[ordered]@{report_version="0.1.0-candidate";catalog_sources=$rows.Count;authority_unknown=$rows.Count;eligible_media_sources=0;media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";rights_review="REQUIRED_PER_SOURCE";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";next_blockers=@("Source-specific owner permission and purpose evidence","Creator/owner-exported local media or permitted direct-file delivery","Retention policy and review","FFmpeg/ffprobe/aria2c/rclone installation and Drive remote/folder configuration","Windows PowerShell 5.1 test evidence","Frame-index/PTS-boundary validation","Human semantic annotation and adjudication","Chunk-duration and decoder benchmarking")}
    Write-JsonAtomic $remaining (Join-Path $out ("pipeline_work_remaining_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json"))
    Write-Output ("Catalog rows: {0}; reference-only template: {1}" -f $rows.Count,$target)
    Write-Output "No media bytes accessed. Every catalog item remains blocked until source-specific authority evidence is supplied."
    return
}
if (-not $InputManifest -or -not (Test-Path -LiteralPath $InputManifest -PathType Leaf)) { throw "Provide -CatalogPath or a valid -InputManifest." }
$m=Get-Content -LiteralPath $InputManifest -Raw | ConvertFrom-Json
if (-not $m.sources -or $m.sources.Count -lt 1) { throw "Input manifest requires a non-empty sources array." }
$outRoot=[IO.Path]::GetFullPath($OutputRoot)
if (-not (Test-Path -LiteralPath $outRoot)) { New-Item -ItemType Directory -Path $outRoot -Force | Out-Null }
$batchHash=Get-TextSha256 ((Get-FileSha256 $InputManifest)+"|"+$ChunkSeconds+"|"+$script:Version)
$batchId="OW2B-"+$batchHash.Substring(0,16)
$batch=Join-Path $outRoot ($batchId+"-"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ"))
if (Test-Path -LiteralPath $batch) { throw "Append-only batch path already exists: $batch" }
New-Item -ItemType Directory -Path $batch | Out-Null
$srcDir=Join-Path $batch "sources"; $chunkDir=Join-Path $batch "chunks"; $labelDir=Join-Path $batch "labels"; $manifestDir=Join-Path $batch "manifests"
$resumeDir=Join-Path $outRoot "download-cache"
New-Item -ItemType Directory -Path $srcDir,$chunkDir,$labelDir,$manifestDir,$resumeDir -Force | Out-Null
$metadataFields=@("upload_date","patch","map","mode","rank","composition","role","hero","creator_group_id","match_group_id")
$metadataGaps=[ordered]@{}
foreach ($field in $metadataFields) { $metadataGaps[$field]=@($m.sources | Where-Object {[string]::IsNullOrWhiteSpace([string]$_.$field)}).Count }
$summary=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;created_at_utc=[DateTime]::UtcNow.ToString("o");chunk_seconds_experimental=$ChunkSeconds;chunk_seconds_status="EXPERIMENTAL_BASELINE_NOT_WINNER";candidate_duration_sweep_seconds=$script:Sweep;metadata_gaps=$metadataGaps;max_working_bytes=([long]$MaxWorkingGB*1GB);sources_declared=$m.sources.Count;sources_blocked=0;sources_processed=0;chunks_created=0;semantic_labels_pending=0;media_bytes_downloaded=0;source_bytes_read=0;chunk_bytes_written=0;drive_backup_status="NOT_RUN";issues=(New-Object System.Collections.Generic.List[object])}
$sourceRecords=New-Object System.Collections.Generic.List[object]; $chunkRecords=New-Object System.Collections.Generic.List[object]; $probeRecords=New-Object System.Collections.Generic.List[object]; $clockMaps=New-Object System.Collections.Generic.List[object]; $chunkCandidates=New-Object System.Collections.Generic.List[object]
$eligibleBytes=[long]0
foreach ($s in $m.sources) {
    $g=Test-AuthorizedSource $s
    if (-not $g.Eligible) {
        $summary.sources_blocked++
        $summary.issues.Add([pscustomobject]@{source_id=$s.source_id;status="BLOCKED";reasons=$g.Reasons})
        $sourceRecords.Add([pscustomobject]@{source_id=$s.source_id;reference_url=$s.reference_url;authority_status=$s.authority_status;media_probe_status="NOT_ELIGIBLE";block_reasons=$g.Reasons})
    } elseif ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $eligibleBytes+=(Get-Item -LiteralPath $s.local_file).Length }
    else { $eligibleBytes+=[long]$s.expected_bytes }
}
$existingCache=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
$estimate=[decimal]$eligibleBytes*2+[decimal]$existingCache.Sum+512MB
if ($estimate -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Estimated source+chunk working set exceeds configured 50-GB ceiling." }
if ($Materialize) {
    if ([string]::IsNullOrWhiteSpace($DriveRemotePath)) { throw "-DriveRemotePath is mandatory; chunk backup is required." }
    foreach ($t in @("ffmpeg","ffprobe","aria2c","rclone")) { if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { throw "Missing required executable: $t" } }
    if ((Get-DiskFreeBytes $outRoot) -lt $estimate) { throw "Insufficient local free space for estimated working set." }
    $ffmpeg=(Get-Command ffmpeg).Source; $ffprobe=(Get-Command ffprobe).Source; $aria2=(Get-Command aria2c).Source; $rclone=(Get-Command rclone).Source

    foreach ($s in $m.sources) {
        if (-not (Test-AuthorizedSource $s).Eligible) { continue }
        $id=Get-SafeToken ([string]$s.source_id)
        if ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $media=(Resolve-Path -LiteralPath $s.local_file).Path }
        else {
            $ext=[IO.Path]::GetExtension(([Uri]$s.direct_file_url).AbsolutePath)
            $urlKey=(Get-TextSha256 ([string]$s.direct_file_url)).Substring(0,12)
            $media=Join-Path $resumeDir ($id+"-"+$urlKey+$ext)
            $needsDownload=(-not (Test-Path -LiteralPath $media -PathType Leaf))
            if (Test-Path -LiteralPath $media -PathType Leaf) {
                if ((Get-Item -LiteralPath $media).Length -eq [long]$s.expected_bytes) { $needsDownload=$false }
                elseif (Test-Path -LiteralPath ($media+".aria2") -PathType Leaf) { $needsDownload=$true }
                else { throw "Existing partial cache file has no aria2 resume control file; manual review required: $id" }
            }
            if ($needsDownload) {
                Invoke-External $aria2 @("--continue=true","--max-connection-per-server=1","--split=1","--max-tries=5","--retry-wait=5","--file-allocation=none","--allow-overwrite=false","--auto-file-renaming=false","--max-redirect=0","--dir=$resumeDir","--out=$([IO.Path]::GetFileName($media))",[string]$s.direct_file_url) "Authorized direct-file download" | Out-Null
            }
            $downloadedSize=(Get-Item -LiteralPath $media).Length
            if ($downloadedSize -ne [long]$s.expected_bytes) { throw "Downloaded byte count differs from expected_bytes for $id; partial object retained in resume cache." }
            $summary.media_bytes_downloaded+=$downloadedSize
        }
        $size=(Get-Item -LiteralPath $media).Length
        if (([decimal]$summary.source_bytes_read+[decimal]$size)*2+512MB -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Actual downloaded bytes exceed the working-set estimate/cap; stopping before probe/chunk." }
        $hash=Get-FileSha256 $media
        if ($s.expected_sha256 -and $hash -ne ([string]$s.expected_sha256).ToLowerInvariant()) { throw "SHA-256 mismatch: $id" }
        $summary.source_bytes_read+=$size
        $probe=Get-SourceProbe $ffprobe $media
        $probeRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;probe_tool="ffprobe";probe_raw_sha256=$probe.RawSha256;stream_index=[int]$probe.Stream.index;codec=$probe.Stream.codec_name;container=$probe.Json.format.format_name})
        $clockMaps.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;stream_index=[int]$probe.Stream.index;start_pts=$probe.Start;end_pts_exclusive=$probe.End;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_status="SOURCE_PTS_AND_RATIONAL_TIMEBASE_CAPTURED";frame_index_status="NOT_BUILT";frame_count="UNKNOWN"})
        $plans=[ordered]@{}
        foreach ($d in $script:Sweep) {
            $plans[[string]$d]=@(New-VirtualChunkPlan $probe.Start $probe.End $probe.Num $probe.Den $d)
            foreach ($candidate in $plans[[string]$d]) { $chunkCandidates.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;target_duration_seconds=$d;chunk_id=$candidate.chunk_id;ownership_start_pts=$candidate.ownership_start_pts;ownership_end_pts_exclusive=$candidate.ownership_end_pts_exclusive;timebase_num=$probe.Num;timebase_den=$probe.Den;boundary_status=$candidate.boundary_status}) }
        }
        $oneDir=Join-Path $chunkDir $id; New-Item -ItemType Directory -Path $oneDir | Out-Null
        $csv=Join-Path $oneDir "segments.csv"; $sourceExtension=[IO.Path]::GetExtension($media)
        if ([string]::IsNullOrWhiteSpace($sourceExtension)) { throw "Source extension is required for container-preserving segmentation." }
        $pattern=Join-Path $oneDir ("chunk_%06d"+$sourceExtension)
        Invoke-External $ffmpeg @("-hide_banner","-y","-i",$media,"-map","0:v:0","-map","0:a?","-c","copy","-f","segment","-segment_time","$ChunkSeconds","-segment_list",$csv,"-segment_list_type","csv","-reset_timestamps","0",$pattern) "FFmpeg segmentation" | Out-Null
        if (-not (Test-Path -LiteralPath $csv -PathType Leaf)) { throw "FFmpeg segment list missing: $id" }
        $rows=@([IO.File]::ReadAllLines($csv) | Where-Object {-not [string]::IsNullOrWhiteSpace($_)} | ConvertFrom-Csv -Header @("start_seconds","end_seconds","file_name"))
        foreach ($row in $rows) {
            $clip=[string]$row.file_name
            if (-not [IO.Path]::IsPathRooted($clip)) { $clip=Join-Path $oneDir $clip }
            if (-not (Test-Path -LiteralPath $clip -PathType Leaf)) { throw "Chunk file missing: $clip" }
            $cp=Get-SourceProbe $ffprobe $clip
            $timebaseSame=($cp.Num -eq $probe.Num -and $cp.Den -eq $probe.Den)
            $csvStart=[decimal]::Parse([string]$row.start_seconds,[Globalization.CultureInfo]::InvariantCulture)
            $ptsStartSeconds=([decimal]$cp.Start*[decimal]$cp.Num/[decimal]$cp.Den)
            $startDeltaTicks=[Math]::Abs(($ptsStartSeconds-$csvStart)*[decimal]$probe.Den/[decimal]$probe.Num)
            $same=($timebaseSame -and $startDeltaTicks -le 1.5)
            $sp=if ($same) {$cp.Start} else {$null}; $ep=if ($same) {$cp.End} else {$null}
            $chunkId=Get-TextSha256 ("$hash|$($probe.Stream.index)|$($probe.Num)/$($probe.Den)|$sp|$ep|$($row.start_seconds)|$($row.end_seconds)|$ChunkSeconds|$script:Version")
            $events=New-Object System.Collections.Generic.List[object]
            foreach ($e in @($s.events)) {
                if ($null -eq $e -or $null -eq $sp -or $null -eq $ep -or $null -eq $e.start_pts -or $null -eq $e.end_pts) { continue }
                if ([long]$e.timebase_num -ne $probe.Num -or [long]$e.timebase_den -ne $probe.Den) { continue }
                if ([long]$e.start_pts -lt $ep -and [long]$e.end_pts -gt $sp) {
                    $events.Add([pscustomobject]@{event_id=[string]$e.event_id;label=[string]$e.label;start_pts=[long]$e.start_pts;end_pts_exclusive=[long]$e.end_pts;review_status=if($e.review_status){[string]$e.review_status}else{"UNREVIEWED"};event_reference_role=if([long]$e.start_pts -ge [long]$sp -and [long]$e.start_pts -lt [long]$ep){"PRIMARY_OWNER_BY_EVENT_ONSET"}else{"CROSS_CHUNK_REFERENCE"};semantic_ground_truth=$false})
                }
            }
            $label=[ordered]@{
                label_record_version="0.1.0-candidate";source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;chunk_file=[IO.Path]::GetFileName($clip)
                source_metadata=[ordered]@{
                    game=if($s.game){$s.game}else{"Overwatch 2"};upload_date=$s.upload_date;upload_year=if([string]$s.upload_date -match "^(?<year>\d{4})-\d{2}-\d{2}"){[int]$Matches.year}else{"UNKNOWN"};patch=if($s.patch){$s.patch}else{"UNKNOWN"}
                    map=if($s.map){$s.map}else{"UNKNOWN"};mode=if($s.mode){$s.mode}else{"UNKNOWN"};rank=if($s.rank){$s.rank}else{"UNKNOWN"}
                    composition=if($s.composition){$s.composition}else{"UNKNOWN"};role=if($s.role){$s.role}else{"UNKNOWN"};hero=if($s.hero){$s.hero}else{"UNKNOWN"}
                    creator_group_id=if($s.creator_group_id){$s.creator_group_id}else{"UNKNOWN"};match_group_id=if($s.match_group_id){$s.match_group_id}else{"UNKNOWN"};review_sampling_priority=if(([string]$s.role).ToUpperInvariant() -eq "SUPPORT" -and ([string]$s.hero).ToUpperInvariant() -in @("MOIRA","KIRIKO")){"SUPPORT_MOIRA_KIRIKO"}elseif(([string]$s.role).ToUpperInvariant() -eq "SUPPORT"){"SUPPORT"}else{"STANDARD"};telemetry_2026_eligibility=if([string]$s.upload_date -match "^2026-\d{2}-\d{2}"){"ELIGIBLE_BY_UPLOAD_YEAR_ONLY"}elseif([string]$s.upload_date -match "^\d{4}-\d{2}-\d{2}"){"OUT_OF_2026_SCOPE"}else{"UNKNOWN_UPLOAD_DATE"}
                }
                source_clock=[ordered]@{stream_index=[int]$probe.Stream.index;timebase_num=$probe.Num;timebase_den=$probe.Den;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;clock_mapping=if($same){"PTS_TIMEBASE_AND_SEGMENT_START_MATCH; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};start_delta_ticks=$startDeltaTicks;frame_index_status="NOT_BUILT";expected_frame_count="UNKNOWN";ffmpeg_start_seconds=[string]$row.start_seconds;ffmpeg_end_seconds=[string]$row.end_seconds;boundary_alignment="KEYFRAME_ALIGNED_APPROXIMATE"}
                event_labels=@($events.ToArray());semantic_label_status=if($events.Count){"ANNOTATION_REVIEW_REQUIRED"}else{"NO_EVENT_ANNOTATIONS_HUMAN_REVIEW_REQUIRED"}
            }
            $labelPath=Join-Path $labelDir ($chunkId+".json")
            Write-JsonAtomic $label $labelPath
            $rec=[pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;job_id=(Get-TextSha256 ($chunkId+"|OW2_VIDEO_INGEST|worker-contract-0.1|ffmpeg-copy-segment"));chunk_relative_path=(Join-Path $id ([IO.Path]::GetFileName($clip)));chunk_bytes=(Get-Item -LiteralPath $clip).Length;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_mapping_status=if($same){"PTS_START_AND_TIMEBASE_MATCH_ONLY; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};event_ids=@($events | ForEach-Object {$_.event_id});label_relative_path=(Join-Path "labels" ($chunkId+".json"));candidate_chunk_counts=[ordered]@{"5"=$plans["5"].Count;"10"=$plans["10"].Count;"20"=$plans["20"].Count;"40"=$plans["40"].Count;"80"=$plans["80"].Count}}
            $chunkRecords.Add($rec); $summary.chunks_created++; $summary.chunk_bytes_written+=$rec.chunk_bytes; $summary.semantic_labels_pending+=$events.Count
        }
        $summary.sources_processed++
        $sourceRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;title=[string]$s.title;reference_url=[string]$s.reference_url;creator_or_source=[string]$s.creator_or_source;source_sha256=$hash;source_bytes=$size;authority_evidence_ref=[string]$s.authority_evidence_ref;authority_evidence_sha256=(Get-FileSha256 ([string]$s.authority_evidence_path));authority_review_status="USER_ATTESTED_NOT_INDEPENDENTLY_VERIFIED";source_owner=[string]$s.source_owner;authority_basis=[string]$s.authority_basis;authority_reviewed_by=[string]$s.authority_reviewed_by;authority_reviewed_at_utc=[string]$s.authority_reviewed_at_utc;permitted_purpose=[string]$s.permitted_purpose;retention_policy_ref=[string]$s.retention_policy_ref;probe_raw_sha256=$probe.RawSha256;probe=[ordered]@{container=$probe.Json.format.format_name;duration_seconds=$probe.Json.format.duration;codec=$probe.Stream.codec_name;width=$probe.Stream.width;height=$probe.Stream.height;timebase_num=$probe.Num;timebase_den=$probe.Den;start_pts=$probe.Start;duration_ts=$probe.Duration;end_pts_exclusive=$probe.End;avg_frame_rate=$probe.Stream.avg_frame_rate;r_frame_rate=$probe.Stream.r_frame_rate;frame_rate_semantics="DESCRIPTIVE_ONLY"};virtual_candidate_plans=$plans})
    }
    $jsonl=($chunkRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 30 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_manifest.jsonl"),$jsonl,(New-Object System.Text.UTF8Encoding($false)))
    $probeJsonl=($probeRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "probe_records.jsonl"),$probeJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $clockJsonl=($clockMaps | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "clock_maps.jsonl"),$clockJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $candidateJsonl=($chunkCandidates | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_candidates.jsonl"),$candidateJsonl,(New-Object System.Text.UTF8Encoding($false)))
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $diskAfter=Get-DiskFreeBytes $outRoot
    $cacheMeasure=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
    $storage=[ordered]@{free_bytes_before=$free;free_bytes_after=$diskAfter;source_bytes=$summary.source_bytes_read;downloaded_bytes=$summary.media_bytes_downloaded;chunk_bytes=$summary.chunk_bytes_written;resume_cache_bytes=[long]$cacheMeasure.Sum;working_set_cap_bytes=([long]$MaxWorkingGB*1GB);peak_working_bytes="NOT_MEASURED"}
    Write-JsonAtomic $storage (Join-Path $batch "storage_ledger.json")
    $batchManifest=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;chunk_seconds_materialized=$ChunkSeconds;duration_sweep_seconds=$script:Sweep;chunking_status="EXPERIMENTAL; NO_WINNER_ESTABLISHED";rights_gate="SOURCE_SPECIFIC_AUTHORITY_REQUIRED";created_at_utc=$summary.created_at_utc}
    Write-JsonAtomic $batchManifest (Join-Path $batch "batch_manifest.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;metadata_gaps=$metadataGaps;chunks_created=$summary.chunks_created;event_chunk_references_pending_review=$summary.semantic_labels_pending;frame_index="NOT_BUILT";frame_count="UNKNOWN";frame_level_labels="NOT_CREATED";human_semantic_adjudication="REQUIRED";event_truth="NOT_ESTABLISHED";chunk_duration_winner="NOT_ESTABLISHED";decoder_benchmark="NOT_RUN";p0_01_schema="0.3.0_DRAFT_NONCANONICAL; F01_F11_REMEDIATION_REQUIRED";rights="USER_ATTESTATION_AND_HASHED_EVIDENCE_CAPTURED; INDEPENDENT_AUTHORITY_NOT_VERIFIED";retention="REFERENCE_REQUIRED; AUTOMATED_DELETION_NOT_IMPLEMENTED";drive_backup="RCLONE_COPY_AND_CHECK_REQUIRED";next_work=@("Review authority and retention evidence per source","Validate source PTS mapping against a frame index and independent PyAV reference","Execute Stage-4 synthetic conformance vectors","Adjudicate event labels and uncertainty intervals","Benchmark 5/10/20/40/80 second virtual candidates and physical chunk boundaries","Resolve P0-01 F01-F11 and implement structural/raw-parser/semantic validation","Measure storage, throughput, RAM and boundary drift")}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    foreach ($name in @("batch_manifest.json","batch_summary.json","source_records.json","chunk_manifest.jsonl","chunk_candidates.jsonl","clock_maps.jsonl","probe_records.jsonl","storage_ledger.json","work_remaining.json")) { Copy-Item -LiteralPath (Join-Path $batch $name) -Destination $manifestDir }

    $remote=$DriveRemotePath.TrimEnd("/")+"/"+$batchId
    foreach ($pair in @(@($chunkDir,"chunks"),@($labelDir,"labels"))) {
        $dest=$remote+"/"+$pair[1]
        Invoke-External $rclone @("copy",$pair[0],$dest,"--checksum","--transfers=1") "Google Drive backup" | Out-Null
        Invoke-External $rclone @("check",$pair[0],$dest,"--one-way") "Google Drive backup verification" | Out-Null
    }
    $summary.drive_backup_status="CHUNKS_AND_LABELS_VERIFIED; MANIFESTS_PENDING"
    $summary.drive_remote_batch=$remote
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_after_chunk_backup.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_after_chunk_backup.json") -Destination $manifestDir
    $manifestRemote=$remote+"/manifests"
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive manifest backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive manifest verification" | Out-Null
    $summary.drive_backup_status="CHUNKS_LABELS_AND_MANIFESTS_VERIFIED"
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_final.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_final.json") -Destination $manifestDir
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive final summary backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive final summary verification" | Out-Null
    Write-Output ("COMPLETE: {0}; sources={1}; blocked={2}; chunks={3}; semantic labels pending={4}; Drive={5}" -f $batchId,$summary.sources_processed,$summary.sources_blocked,$summary.chunks_created,$summary.semantic_labels_pending,$remote)
} else {
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;blocked_sources=$summary.sources_blocked;eligible_sources=($m.sources.Count-$summary.sources_blocked);media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";metadata_gaps=$metadataGaps;rights="USER_ATTESTED_EVIDENCE_REQUIRED";frame_index="NOT_BUILT";chunk_duration_winner="NOT_ESTABLISHED";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";drive_backup="NOT_RUN";next_step="Complete source-specific authority/retention fields; configure tools and Drive remote; run -Materialize only for approved inputs."}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-Output ("PREFLIGHT ONLY: eligible={0}; blocked={1}; media bytes untouched; estimated working bytes={2:N0}" -f ($m.sources.Count-$summary.sources_blocked),$summary.sources_blocked,$estimate)
}
) { $uploadDate=$field; break } } }
        $verification=if($headerAligned -and $fields.ContainsKey("verification")){$fields["verification"]}else{"STATUS_NOT_EXPLICIT"}
        $catalogEvidence=if($headerAligned -and $fields.ContainsKey("evidence")){$fields["evidence"]}else{$null}
        $host=([Uri]$url).Host
        $rows.Add([ordered]@{
            source_id=$p[0]; title=$title; creator_or_source=$creator; signal=$signal
            reference_url=$url; platform_host=$host; catalog_verification=$verification
            catalog_evidence=$catalogEvidence; catalog_headers=$headers; catalog_row_fields=$p
            submitted_at_utc=[DateTime]::UtcNow.ToString("o")
            upload_date=$uploadDate; patch=$null; map=$null; mode=$null; rank=$null; composition=$null; role=$null; hero=$null
            creator_group_id=$null; match_group_id=$null; events=@()
            authority_status="UNKNOWN"; authority_evidence_ref=$null; authority_evidence_path=$null; authority_evidence_sha256=$null
            source_owner=$null; authority_basis=$null; authority_reviewed_by=$null; authority_reviewed_at_utc=$null
            permitted_purpose=$null; retention_policy_ref=$null; acquisition_method=$null; local_file=$null
            direct_file_url=$null; expected_bytes=$null; expected_sha256=$null
            note="REFERENCE_ONLY; PUBLIC_VISIBILITY_IS_NOT_ACQUISITION_PERMISSION"
        })
    }
    return @($rows.ToArray())
}
function Get-SourceProbe([string]$Ffprobe,[string]$Path) {
    $raw=& $Ffprobe @("-v","error","-select_streams","v:0","-show_streams","-show_format","-of","json",$Path) 2>&1
    if ($LASTEXITCODE -ne 0) { throw "ffprobe failed: $($raw -join ' ')" }
    $j=($raw -join [Environment]::NewLine) | ConvertFrom-Json
    if (-not $j.streams -or $null -eq $j.streams[0].start_pts -or $null -eq $j.streams[0].duration_ts) { throw "Missing video stream/start_pts/duration_ts; refusing to invent clock data." }
    $tb=([string]$j.streams[0].time_base).Split("/")
    if ($tb.Count -ne 2 -or [long]$tb[0] -le 0 -or [long]$tb[1] -le 0) { throw "Invalid source rational time_base." }
    return [pscustomobject]@{Json=$j;RawSha256=(Get-TextSha256 ($raw -join [Environment]::NewLine));Stream=$j.streams[0];Start=[long]$j.streams[0].start_pts;Duration=[long]$j.streams[0].duration_ts;End=([long]$j.streams[0].start_pts+[long]$j.streams[0].duration_ts);Num=[long]$tb[0];Den=[long]$tb[1]}
}
function New-VirtualChunkPlan([long]$StartPts,[long]$EndPts,[long]$Num,[long]$Den,[int]$Seconds) {
    if ($EndPts -le $StartPts -or $Num -le 0 -or $Den -le 0) { throw "Invalid PTS range/timebase." }
    $ticks=[long][Math]::Floor(([decimal]$Seconds*[decimal]$Den)/[decimal]$Num)
    if ($ticks -lt 1) { throw "Chunk duration below one source tick." }
    $out=New-Object System.Collections.Generic.List[object]; $i=0; $cur=$StartPts
    while ($cur -lt $EndPts) {
        $n=[long][Math]::Min([decimal]$EndPts,([decimal]$cur+[decimal]$ticks))
        if ($n -le $cur) { throw "Non-advancing PTS boundary." }
        $key="$StartPts|$EndPts|$Num/$Den|$Seconds|$cur|$n"
        $out.Add([pscustomobject]@{chunk_index=$i;chunk_id=(Get-TextSha256 $key);ownership_start_pts=$cur;ownership_end_pts_exclusive=$n;ownership_interval="[$cur,$n)";duration_seconds_exact=([decimal]($n-$cur)*$Num/$Den).ToString([Globalization.CultureInfo]::InvariantCulture);boundary_status="PLANNED_ONLY_FRAME_SNAP_NOT_ESTABLISHED";overlap_owner=$false})
        $cur=$n; $i++
    }
    return @($out.ToArray())
}
function Invoke-External([string]$Exe,[string[]]$Args,[string]$Purpose) {
    $o=& $Exe @Args 2>&1
    if ($LASTEXITCODE -ne 0) { throw "$Purpose failed (exit $LASTEXITCODE): $($o -join ' ')" }
    return @($o)
}
function Write-JsonAtomic($Object,[string]$Path) {
    if (Test-Path -LiteralPath $Path) { throw "Refusing to overwrite existing artifact: $Path" }
    $tmp=$Path+".tmp-"+[Guid]::NewGuid().ToString("N")
    [IO.File]::WriteAllText($tmp,(ConvertTo-Json -InputObject $Object -Depth 60),(New-Object System.Text.UTF8Encoding($false)))
    Move-Item -LiteralPath $tmp -Destination $Path
}
function Get-DiskFreeBytes([string]$Path) {
    $root=[IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Path))
    return [long](Get-PSDrive -Name $root.Substring(0,1)).Free
}
function Invoke-SelfTest {
    $script:Assertions=0
    $p=@(New-VirtualChunkPlan 0 20000 1 1000 5)
    Assert-True ($p.Count -eq 4) "20 seconds at 5-second intervals produces four chunks"
    Assert-True ($p[0].ownership_interval -eq "[0,5000)") "half-open first range"
    Assert-True ($p[3].ownership_interval -eq "[15000,20000)") "terminal range"
    $e=[pscustomobject]@{start_pts=4700;end_pts=5600}
    $cross=@($p | Where-Object {$e.start_pts -lt $_.ownership_end_pts_exclusive -and $e.end_pts -gt $_.ownership_start_pts})
    Assert-True ($cross.Count -eq 2) "one event may reference both chunks it overlaps"
    $edge=[pscustomobject]@{start_pts=5000;end_pts=5100}
    $edgeMatches=@($p | Where-Object {$edge.start_pts -lt $_.ownership_end_pts_exclusive -and $edge.end_pts -gt $_.ownership_start_pts})
    Assert-True ($edgeMatches.Count -eq 1 -and $edgeMatches[0].chunk_index -eq 1) "half-open boundary belongs to exactly the next chunk"
    Assert-True ($p[0].chunk_id -eq (New-VirtualChunkPlan 0 20000 1 1000 5)[0].chunk_id) "deterministic chunk identity"
    $unknown=[pscustomobject]@{authority_status="UNKNOWN";acquisition_method=$null}
    Assert-True (-not (Test-AuthorizedSource $unknown).Eligible) "unknown rights fail closed"
    $evidence=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllText($evidence,"SYNTHETIC AUTHORITY EVIDENCE")
        $evidenceHash=Get-FileSha256 $evidence
        $base=@{authority_status="AUTHORIZED";authority_evidence_ref="SYNTHETIC-REF";authority_evidence_path=$evidence;authority_evidence_sha256=$evidenceHash;source_owner="SYNTHETIC_OWNER";authority_basis="SYNTHETIC_TEST_ONLY";authority_reviewed_by="SYNTHETIC_REVIEWER";authority_reviewed_at_utc="2026-01-01T00:00:00Z";permitted_purpose="offline synthetic test";retention_policy_ref="synthetic-retention"}
        $yt=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://www.youtube.com/watch?v=x";expected_bytes=100})
        $g=Test-AuthorizedSource $yt
        Assert-True (-not $g.Eligible -and $g.Reasons -contains "PLATFORM_MEDIA_URL_NOT_SUPPORTED") "YouTube reference is not a direct file download"
        $ok=[pscustomobject]($base + @{acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $ok).Eligible) "owner-supplied direct file with hashed evidence and human review can pass preflight"
        $badHash=[pscustomobject]($base + @{authority_evidence_sha256=("0"*64);acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $badHash).Reasons -contains "AUTHORITY_EVIDENCE_HASH_MISMATCH") "authority evidence hash mismatch blocks source"
        $noRetention=[pscustomobject]($base + @{retention_policy_ref=$null;acquisition_method="OWNER_SUPPLIED_DIRECT_FILE_URL";direct_file_url="https://media.example.org/owner.mp4";expected_bytes=100})
        Assert-True ((Test-AuthorizedSource $noRetention).Reasons -contains "RETENTION_POLICY_MISSING") "missing retention policy blocks source"
    } finally { [IO.File]::Delete($evidence) }
    Assert-True ((Get-TextSha256 "abc").Length -eq 64) "SHA-256 output length"
    $catalogTemp=[IO.Path]::GetTempFileName()
    try {
        [IO.File]::WriteAllLines($catalogTemp,@("| OWV-T1 | First title | Creator A | Coaching | https://media.example.org/a.mp4 | VERIFIED |","| OWV-T2 | Second title | Creator B | 2026-01-02 | https://media.example.org/b.mp4 | Signal text | Source note |"))
        $catalogRows=@(Get-CatalogRows $catalogTemp)
        Assert-True ($catalogRows.Count -eq 2) "catalog parser must accept multiple table layouts"
        Assert-True ($catalogRows[1].reference_url -eq "https://media.example.org/b.mp4") "catalog parser locates URL regardless of column position"
        Assert-True ($catalogRows[1].catalog_verification -eq "STATUS_NOT_EXPLICIT") "catalog parser does not infer verification status"
    } finally { [IO.File]::Delete($catalogTemp) }
    Write-Output ("PASS: {0} synthetic assertions" -f $script:Assertions)
}
if ($SelfTest) { Invoke-SelfTest; return }

if ($CatalogPath) {
    $rows=Get-CatalogRows $CatalogPath
    $out=[IO.Path]::GetFullPath($OutputRoot)
    if (-not (Test-Path -LiteralPath $out)) { New-Item -ItemType Directory -Path $out -Force | Out-Null }
    $target=Join-Path $out ("acquisition_intake_template_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json")
    Write-JsonAtomic ([ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";rights_state="UNKNOWN_DEFERRED";generated_at_utc=[DateTime]::UtcNow.ToString("o");source_count=$rows.Count;sources=$rows}) $target
    $remaining=[ordered]@{report_version="0.1.0-candidate";catalog_sources=$rows.Count;authority_unknown=$rows.Count;eligible_media_sources=0;media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";rights_review="REQUIRED_PER_SOURCE";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";next_blockers=@("Source-specific owner permission and purpose evidence","Creator/owner-exported local media or permitted direct-file delivery","Retention policy and review","FFmpeg/ffprobe/aria2c/rclone installation and Drive remote/folder configuration","Windows PowerShell 5.1 test evidence","Frame-index/PTS-boundary validation","Human semantic annotation and adjudication","Chunk-duration and decoder benchmarking")}
    Write-JsonAtomic $remaining (Join-Path $out ("pipeline_work_remaining_"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")+".json"))
    Write-Output ("Catalog rows: {0}; reference-only template: {1}" -f $rows.Count,$target)
    Write-Output "No media bytes accessed. Every catalog item remains blocked until source-specific authority evidence is supplied."
    return
}
if (-not $InputManifest -or -not (Test-Path -LiteralPath $InputManifest -PathType Leaf)) { throw "Provide -CatalogPath or a valid -InputManifest." }
$m=Get-Content -LiteralPath $InputManifest -Raw | ConvertFrom-Json
if (-not $m.sources -or $m.sources.Count -lt 1) { throw "Input manifest requires a non-empty sources array." }
$outRoot=[IO.Path]::GetFullPath($OutputRoot)
if (-not (Test-Path -LiteralPath $outRoot)) { New-Item -ItemType Directory -Path $outRoot -Force | Out-Null }
$batchHash=Get-TextSha256 ((Get-FileSha256 $InputManifest)+"|"+$ChunkSeconds+"|"+$script:Version)
$batchId="OW2B-"+$batchHash.Substring(0,16)
$batch=Join-Path $outRoot ($batchId+"-"+[DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ"))
if (Test-Path -LiteralPath $batch) { throw "Append-only batch path already exists: $batch" }
New-Item -ItemType Directory -Path $batch | Out-Null
$srcDir=Join-Path $batch "sources"; $chunkDir=Join-Path $batch "chunks"; $labelDir=Join-Path $batch "labels"; $manifestDir=Join-Path $batch "manifests"
$resumeDir=Join-Path $outRoot "download-cache"
New-Item -ItemType Directory -Path $srcDir,$chunkDir,$labelDir,$manifestDir,$resumeDir -Force | Out-Null
$metadataFields=@("upload_date","patch","map","mode","rank","composition","role","hero","creator_group_id","match_group_id")
$metadataGaps=[ordered]@{}
foreach ($field in $metadataFields) { $metadataGaps[$field]=@($m.sources | Where-Object {[string]::IsNullOrWhiteSpace([string]$_.$field)}).Count }
$summary=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;created_at_utc=[DateTime]::UtcNow.ToString("o");chunk_seconds_experimental=$ChunkSeconds;chunk_seconds_status="EXPERIMENTAL_BASELINE_NOT_WINNER";candidate_duration_sweep_seconds=$script:Sweep;metadata_gaps=$metadataGaps;max_working_bytes=([long]$MaxWorkingGB*1GB);sources_declared=$m.sources.Count;sources_blocked=0;sources_processed=0;chunks_created=0;semantic_labels_pending=0;media_bytes_downloaded=0;source_bytes_read=0;chunk_bytes_written=0;drive_backup_status="NOT_RUN";issues=(New-Object System.Collections.Generic.List[object])}
$sourceRecords=New-Object System.Collections.Generic.List[object]; $chunkRecords=New-Object System.Collections.Generic.List[object]; $probeRecords=New-Object System.Collections.Generic.List[object]; $clockMaps=New-Object System.Collections.Generic.List[object]; $chunkCandidates=New-Object System.Collections.Generic.List[object]
$eligibleBytes=[long]0
foreach ($s in $m.sources) {
    $g=Test-AuthorizedSource $s
    if (-not $g.Eligible) {
        $summary.sources_blocked++
        $summary.issues.Add([pscustomobject]@{source_id=$s.source_id;status="BLOCKED";reasons=$g.Reasons})
        $sourceRecords.Add([pscustomobject]@{source_id=$s.source_id;reference_url=$s.reference_url;authority_status=$s.authority_status;media_probe_status="NOT_ELIGIBLE";block_reasons=$g.Reasons})
    } elseif ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $eligibleBytes+=(Get-Item -LiteralPath $s.local_file).Length }
    else { $eligibleBytes+=[long]$s.expected_bytes }
}
$existingCache=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
$estimate=[decimal]$eligibleBytes*2+[decimal]$existingCache.Sum+512MB
if ($estimate -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Estimated source+chunk working set exceeds configured 50-GB ceiling." }
if ($Materialize) {
    if ([string]::IsNullOrWhiteSpace($DriveRemotePath)) { throw "-DriveRemotePath is mandatory; chunk backup is required." }
    foreach ($t in @("ffmpeg","ffprobe","aria2c","rclone")) { if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { throw "Missing required executable: $t" } }
    if ((Get-DiskFreeBytes $outRoot) -lt $estimate) { throw "Insufficient local free space for estimated working set." }
    $ffmpeg=(Get-Command ffmpeg).Source; $ffprobe=(Get-Command ffprobe).Source; $aria2=(Get-Command aria2c).Source; $rclone=(Get-Command rclone).Source

    foreach ($s in $m.sources) {
        if (-not (Test-AuthorizedSource $s).Eligible) { continue }
        $id=Get-SafeToken ([string]$s.source_id)
        if ($s.acquisition_method -eq "OWNER_EXPORT_LOCAL_FILE") { $media=(Resolve-Path -LiteralPath $s.local_file).Path }
        else {
            $ext=[IO.Path]::GetExtension(([Uri]$s.direct_file_url).AbsolutePath)
            $urlKey=(Get-TextSha256 ([string]$s.direct_file_url)).Substring(0,12)
            $media=Join-Path $resumeDir ($id+"-"+$urlKey+$ext)
            $needsDownload=(-not (Test-Path -LiteralPath $media -PathType Leaf))
            if (Test-Path -LiteralPath $media -PathType Leaf) {
                if ((Get-Item -LiteralPath $media).Length -eq [long]$s.expected_bytes) { $needsDownload=$false }
                elseif (Test-Path -LiteralPath ($media+".aria2") -PathType Leaf) { $needsDownload=$true }
                else { throw "Existing partial cache file has no aria2 resume control file; manual review required: $id" }
            }
            if ($needsDownload) {
                Invoke-External $aria2 @("--continue=true","--max-connection-per-server=1","--split=1","--max-tries=5","--retry-wait=5","--file-allocation=none","--allow-overwrite=false","--auto-file-renaming=false","--max-redirect=0","--dir=$resumeDir","--out=$([IO.Path]::GetFileName($media))",[string]$s.direct_file_url) "Authorized direct-file download" | Out-Null
            }
            $downloadedSize=(Get-Item -LiteralPath $media).Length
            if ($downloadedSize -ne [long]$s.expected_bytes) { throw "Downloaded byte count differs from expected_bytes for $id; partial object retained in resume cache." }
            $summary.media_bytes_downloaded+=$downloadedSize
        }
        $size=(Get-Item -LiteralPath $media).Length
        if (([decimal]$summary.source_bytes_read+[decimal]$size)*2+512MB -gt ([decimal]$MaxWorkingGB*1GB)) { throw "Actual downloaded bytes exceed the working-set estimate/cap; stopping before probe/chunk." }
        $hash=Get-FileSha256 $media
        if ($s.expected_sha256 -and $hash -ne ([string]$s.expected_sha256).ToLowerInvariant()) { throw "SHA-256 mismatch: $id" }
        $summary.source_bytes_read+=$size
        $probe=Get-SourceProbe $ffprobe $media
        $probeRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;probe_tool="ffprobe";probe_raw_sha256=$probe.RawSha256;stream_index=[int]$probe.Stream.index;codec=$probe.Stream.codec_name;container=$probe.Json.format.format_name})
        $clockMaps.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;stream_index=[int]$probe.Stream.index;start_pts=$probe.Start;end_pts_exclusive=$probe.End;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_status="SOURCE_PTS_AND_RATIONAL_TIMEBASE_CAPTURED";frame_index_status="NOT_BUILT";frame_count="UNKNOWN"})
        $plans=[ordered]@{}
        foreach ($d in $script:Sweep) {
            $plans[[string]$d]=@(New-VirtualChunkPlan $probe.Start $probe.End $probe.Num $probe.Den $d)
            foreach ($candidate in $plans[[string]$d]) { $chunkCandidates.Add([pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;target_duration_seconds=$d;chunk_id=$candidate.chunk_id;ownership_start_pts=$candidate.ownership_start_pts;ownership_end_pts_exclusive=$candidate.ownership_end_pts_exclusive;timebase_num=$probe.Num;timebase_den=$probe.Den;boundary_status=$candidate.boundary_status}) }
        }
        $oneDir=Join-Path $chunkDir $id; New-Item -ItemType Directory -Path $oneDir | Out-Null
        $csv=Join-Path $oneDir "segments.csv"; $sourceExtension=[IO.Path]::GetExtension($media)
        if ([string]::IsNullOrWhiteSpace($sourceExtension)) { throw "Source extension is required for container-preserving segmentation." }
        $pattern=Join-Path $oneDir ("chunk_%06d"+$sourceExtension)
        Invoke-External $ffmpeg @("-hide_banner","-y","-i",$media,"-map","0:v:0","-map","0:a?","-c","copy","-f","segment","-segment_time","$ChunkSeconds","-segment_list",$csv,"-segment_list_type","csv","-reset_timestamps","0",$pattern) "FFmpeg segmentation" | Out-Null
        if (-not (Test-Path -LiteralPath $csv -PathType Leaf)) { throw "FFmpeg segment list missing: $id" }
        $rows=@([IO.File]::ReadAllLines($csv) | Where-Object {-not [string]::IsNullOrWhiteSpace($_)} | ConvertFrom-Csv -Header @("start_seconds","end_seconds","file_name"))
        foreach ($row in $rows) {
            $clip=[string]$row.file_name
            if (-not [IO.Path]::IsPathRooted($clip)) { $clip=Join-Path $oneDir $clip }
            if (-not (Test-Path -LiteralPath $clip -PathType Leaf)) { throw "Chunk file missing: $clip" }
            $cp=Get-SourceProbe $ffprobe $clip
            $timebaseSame=($cp.Num -eq $probe.Num -and $cp.Den -eq $probe.Den)
            $csvStart=[decimal]::Parse([string]$row.start_seconds,[Globalization.CultureInfo]::InvariantCulture)
            $ptsStartSeconds=([decimal]$cp.Start*[decimal]$cp.Num/[decimal]$cp.Den)
            $startDeltaTicks=[Math]::Abs(($ptsStartSeconds-$csvStart)*[decimal]$probe.Den/[decimal]$probe.Num)
            $same=($timebaseSame -and $startDeltaTicks -le 1.5)
            $sp=if ($same) {$cp.Start} else {$null}; $ep=if ($same) {$cp.End} else {$null}
            $chunkId=Get-TextSha256 ("$hash|$($probe.Stream.index)|$($probe.Num)/$($probe.Den)|$sp|$ep|$($row.start_seconds)|$($row.end_seconds)|$ChunkSeconds|$script:Version")
            $events=New-Object System.Collections.Generic.List[object]
            foreach ($e in @($s.events)) {
                if ($null -eq $e -or $null -eq $sp -or $null -eq $ep -or $null -eq $e.start_pts -or $null -eq $e.end_pts) { continue }
                if ([long]$e.timebase_num -ne $probe.Num -or [long]$e.timebase_den -ne $probe.Den) { continue }
                if ([long]$e.start_pts -lt $ep -and [long]$e.end_pts -gt $sp) {
                    $events.Add([pscustomobject]@{event_id=[string]$e.event_id;label=[string]$e.label;start_pts=[long]$e.start_pts;end_pts_exclusive=[long]$e.end_pts;review_status=if($e.review_status){[string]$e.review_status}else{"UNREVIEWED"};event_reference_role=if([long]$e.start_pts -ge [long]$sp -and [long]$e.start_pts -lt [long]$ep){"PRIMARY_OWNER_BY_EVENT_ONSET"}else{"CROSS_CHUNK_REFERENCE"};semantic_ground_truth=$false})
                }
            }
            $label=[ordered]@{
                label_record_version="0.1.0-candidate";source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;chunk_file=[IO.Path]::GetFileName($clip)
                source_metadata=[ordered]@{
                    game=if($s.game){$s.game}else{"Overwatch 2"};upload_date=$s.upload_date;upload_year=if([string]$s.upload_date -match "^(?<year>\d{4})-\d{2}-\d{2}"){[int]$Matches.year}else{"UNKNOWN"};patch=if($s.patch){$s.patch}else{"UNKNOWN"}
                    map=if($s.map){$s.map}else{"UNKNOWN"};mode=if($s.mode){$s.mode}else{"UNKNOWN"};rank=if($s.rank){$s.rank}else{"UNKNOWN"}
                    composition=if($s.composition){$s.composition}else{"UNKNOWN"};role=if($s.role){$s.role}else{"UNKNOWN"};hero=if($s.hero){$s.hero}else{"UNKNOWN"}
                    creator_group_id=if($s.creator_group_id){$s.creator_group_id}else{"UNKNOWN"};match_group_id=if($s.match_group_id){$s.match_group_id}else{"UNKNOWN"};review_sampling_priority=if(([string]$s.role).ToUpperInvariant() -eq "SUPPORT" -and ([string]$s.hero).ToUpperInvariant() -in @("MOIRA","KIRIKO")){"SUPPORT_MOIRA_KIRIKO"}elseif(([string]$s.role).ToUpperInvariant() -eq "SUPPORT"){"SUPPORT"}else{"STANDARD"};telemetry_2026_eligibility=if([string]$s.upload_date -match "^2026-\d{2}-\d{2}"){"ELIGIBLE_BY_UPLOAD_YEAR_ONLY"}elseif([string]$s.upload_date -match "^\d{4}-\d{2}-\d{2}"){"OUT_OF_2026_SCOPE"}else{"UNKNOWN_UPLOAD_DATE"}
                }
                source_clock=[ordered]@{stream_index=[int]$probe.Stream.index;timebase_num=$probe.Num;timebase_den=$probe.Den;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;clock_mapping=if($same){"PTS_TIMEBASE_AND_SEGMENT_START_MATCH; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};start_delta_ticks=$startDeltaTicks;frame_index_status="NOT_BUILT";expected_frame_count="UNKNOWN";ffmpeg_start_seconds=[string]$row.start_seconds;ffmpeg_end_seconds=[string]$row.end_seconds;boundary_alignment="KEYFRAME_ALIGNED_APPROXIMATE"}
                event_labels=@($events.ToArray());semantic_label_status=if($events.Count){"ANNOTATION_REVIEW_REQUIRED"}else{"NO_EVENT_ANNOTATIONS_HUMAN_REVIEW_REQUIRED"}
            }
            $labelPath=Join-Path $labelDir ($chunkId+".json")
            Write-JsonAtomic $label $labelPath
            $rec=[pscustomobject]@{source_id=[string]$s.source_id;source_sha256=$hash;chunk_id=$chunkId;job_id=(Get-TextSha256 ($chunkId+"|OW2_VIDEO_INGEST|worker-contract-0.1|ffmpeg-copy-segment"));chunk_relative_path=(Join-Path $id ([IO.Path]::GetFileName($clip)));chunk_bytes=(Get-Item -LiteralPath $clip).Length;chunk_start_pts=$sp;chunk_end_pts_exclusive=$ep;timebase_num=$probe.Num;timebase_den=$probe.Den;clock_mapping_status=if($same){"PTS_START_AND_TIMEBASE_MATCH_ONLY; END_BOUNDARY_NOT_INDEPENDENTLY_VERIFIED"}else{"UNKNOWN"};event_ids=@($events | ForEach-Object {$_.event_id});label_relative_path=(Join-Path "labels" ($chunkId+".json"));candidate_chunk_counts=[ordered]@{"5"=$plans["5"].Count;"10"=$plans["10"].Count;"20"=$plans["20"].Count;"40"=$plans["40"].Count;"80"=$plans["80"].Count}}
            $chunkRecords.Add($rec); $summary.chunks_created++; $summary.chunk_bytes_written+=$rec.chunk_bytes; $summary.semantic_labels_pending+=$events.Count
        }
        $summary.sources_processed++
        $sourceRecords.Add([pscustomobject]@{source_id=[string]$s.source_id;title=[string]$s.title;reference_url=[string]$s.reference_url;creator_or_source=[string]$s.creator_or_source;source_sha256=$hash;source_bytes=$size;authority_evidence_ref=[string]$s.authority_evidence_ref;authority_evidence_sha256=(Get-FileSha256 ([string]$s.authority_evidence_path));authority_review_status="USER_ATTESTED_NOT_INDEPENDENTLY_VERIFIED";source_owner=[string]$s.source_owner;authority_basis=[string]$s.authority_basis;authority_reviewed_by=[string]$s.authority_reviewed_by;authority_reviewed_at_utc=[string]$s.authority_reviewed_at_utc;permitted_purpose=[string]$s.permitted_purpose;retention_policy_ref=[string]$s.retention_policy_ref;probe_raw_sha256=$probe.RawSha256;probe=[ordered]@{container=$probe.Json.format.format_name;duration_seconds=$probe.Json.format.duration;codec=$probe.Stream.codec_name;width=$probe.Stream.width;height=$probe.Stream.height;timebase_num=$probe.Num;timebase_den=$probe.Den;start_pts=$probe.Start;duration_ts=$probe.Duration;end_pts_exclusive=$probe.End;avg_frame_rate=$probe.Stream.avg_frame_rate;r_frame_rate=$probe.Stream.r_frame_rate;frame_rate_semantics="DESCRIPTIVE_ONLY"};virtual_candidate_plans=$plans})
    }
    $jsonl=($chunkRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 30 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_manifest.jsonl"),$jsonl,(New-Object System.Text.UTF8Encoding($false)))
    $probeJsonl=($probeRecords | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "probe_records.jsonl"),$probeJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $clockJsonl=($clockMaps | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "clock_maps.jsonl"),$clockJsonl,(New-Object System.Text.UTF8Encoding($false)))
    $candidateJsonl=($chunkCandidates | ForEach-Object {ConvertTo-Json -InputObject $_ -Depth 20 -Compress}) -join [Environment]::NewLine
    [IO.File]::WriteAllText((Join-Path $batch "chunk_candidates.jsonl"),$candidateJsonl,(New-Object System.Text.UTF8Encoding($false)))
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $diskAfter=Get-DiskFreeBytes $outRoot
    $cacheMeasure=Get-ChildItem -LiteralPath $resumeDir -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
    $storage=[ordered]@{free_bytes_before=$free;free_bytes_after=$diskAfter;source_bytes=$summary.source_bytes_read;downloaded_bytes=$summary.media_bytes_downloaded;chunk_bytes=$summary.chunk_bytes_written;resume_cache_bytes=[long]$cacheMeasure.Sum;working_set_cap_bytes=([long]$MaxWorkingGB*1GB);peak_working_bytes="NOT_MEASURED"}
    Write-JsonAtomic $storage (Join-Path $batch "storage_ledger.json")
    $batchManifest=[ordered]@{manifest_version=$script:Version;canonical_status="NONCANONICAL_CANDIDATE";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;chunk_seconds_materialized=$ChunkSeconds;duration_sweep_seconds=$script:Sweep;chunking_status="EXPERIMENTAL; NO_WINNER_ESTABLISHED";rights_gate="SOURCE_SPECIFIC_AUTHORITY_REQUIRED";created_at_utc=$summary.created_at_utc}
    Write-JsonAtomic $batchManifest (Join-Path $batch "batch_manifest.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;processed_sources=$summary.sources_processed;blocked_sources=$summary.sources_blocked;metadata_gaps=$metadataGaps;chunks_created=$summary.chunks_created;event_chunk_references_pending_review=$summary.semantic_labels_pending;frame_index="NOT_BUILT";frame_count="UNKNOWN";frame_level_labels="NOT_CREATED";human_semantic_adjudication="REQUIRED";event_truth="NOT_ESTABLISHED";chunk_duration_winner="NOT_ESTABLISHED";decoder_benchmark="NOT_RUN";p0_01_schema="0.3.0_DRAFT_NONCANONICAL; F01_F11_REMEDIATION_REQUIRED";rights="USER_ATTESTATION_AND_HASHED_EVIDENCE_CAPTURED; INDEPENDENT_AUTHORITY_NOT_VERIFIED";retention="REFERENCE_REQUIRED; AUTOMATED_DELETION_NOT_IMPLEMENTED";drive_backup="RCLONE_COPY_AND_CHECK_REQUIRED";next_work=@("Review authority and retention evidence per source","Validate source PTS mapping against a frame index and independent PyAV reference","Execute Stage-4 synthetic conformance vectors","Adjudicate event labels and uncertainty intervals","Benchmark 5/10/20/40/80 second virtual candidates and physical chunk boundaries","Resolve P0-01 F01-F11 and implement structural/raw-parser/semantic validation","Measure storage, throughput, RAM and boundary drift")}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    foreach ($name in @("batch_manifest.json","batch_summary.json","source_records.json","chunk_manifest.jsonl","chunk_candidates.jsonl","clock_maps.jsonl","probe_records.jsonl","storage_ledger.json","work_remaining.json")) { Copy-Item -LiteralPath (Join-Path $batch $name) -Destination $manifestDir }

    $remote=$DriveRemotePath.TrimEnd("/")+"/"+$batchId
    foreach ($pair in @(@($chunkDir,"chunks"),@($labelDir,"labels"))) {
        $dest=$remote+"/"+$pair[1]
        Invoke-External $rclone @("copy",$pair[0],$dest,"--checksum","--transfers=1") "Google Drive backup" | Out-Null
        Invoke-External $rclone @("check",$pair[0],$dest,"--one-way") "Google Drive backup verification" | Out-Null
    }
    $summary.drive_backup_status="CHUNKS_AND_LABELS_VERIFIED; MANIFESTS_PENDING"
    $summary.drive_remote_batch=$remote
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_after_chunk_backup.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_after_chunk_backup.json") -Destination $manifestDir
    $manifestRemote=$remote+"/manifests"
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive manifest backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive manifest verification" | Out-Null
    $summary.drive_backup_status="CHUNKS_LABELS_AND_MANIFESTS_VERIFIED"
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary_final.json")
    Copy-Item -LiteralPath (Join-Path $batch "batch_summary_final.json") -Destination $manifestDir
    Invoke-External $rclone @("copy",$manifestDir,$manifestRemote,"--checksum","--transfers=1") "Google Drive final summary backup" | Out-Null
    Invoke-External $rclone @("check",$manifestDir,$manifestRemote,"--one-way") "Google Drive final summary verification" | Out-Null
    Write-Output ("COMPLETE: {0}; sources={1}; blocked={2}; chunks={3}; semantic labels pending={4}; Drive={5}" -f $batchId,$summary.sources_processed,$summary.sources_blocked,$summary.chunks_created,$summary.semantic_labels_pending,$remote)
} else {
    Write-JsonAtomic $summary (Join-Path $batch "batch_summary.json")
    Write-JsonAtomic @($sourceRecords.ToArray()) (Join-Path $batch "source_records.json")
    $remaining=[ordered]@{report_version="0.1.0-candidate";batch_id=$batchId;source_count=$m.sources.Count;blocked_sources=$summary.sources_blocked;eligible_sources=($m.sources.Count-$summary.sources_blocked);media_bytes_acquired=0;chunking="NOT_STARTED";event_annotation="NOT_STARTED";metadata_gaps=$metadataGaps;rights="USER_ATTESTED_EVIDENCE_REQUIRED";frame_index="NOT_BUILT";chunk_duration_winner="NOT_ESTABLISHED";schema="P0-01_0.3.0_DRAFT_NONCANONICAL_F01_F11_REMEDIATION_REQUIRED";drive_backup="NOT_RUN";next_step="Complete source-specific authority/retention fields; configure tools and Drive remote; run -Materialize only for approved inputs."}
    Write-JsonAtomic $remaining (Join-Path $batch "work_remaining.json")
    Write-Output ("PREFLIGHT ONLY: eligible={0}; blocked={1}; media bytes untouched; estimated working bytes={2:N0}" -f ($m.sources.Count-$summary.sources_blocked),$summary.sources_blocked,$estimate)
}
