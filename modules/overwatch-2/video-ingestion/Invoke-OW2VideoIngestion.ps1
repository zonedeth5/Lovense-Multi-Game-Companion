#requires -Version 5.1
<#
.SYNOPSIS
  Offline-first Overwatch 2 video inventory, authorized intake, chunking and labeling.
.DESCRIPTION
  PowerShell 5.1 single-file runner. Defaults to metadata-only inventory.
  Acquisition is opt-in and requires per-source authorization evidence plus a direct
  media URL. YouTube watch/short links are deliberately never downloaded.
  Requires ffmpeg.exe and ffprobe.exe for media processing.
#>
[CmdletBinding()]
param(
  [ValidateSet('Inventory','Process')][string]$Mode = 'Inventory',
  [string]$ManifestPath = (Join-Path $PSScriptRoot 'sources.json'),
  [string]$OutputRoot = (Join-Path $PSScriptRoot 'video_ingestion_output'),
  [string]$BackupRoot = '',
  [ValidateRange(30,3600)][int]$TargetChunkSeconds = 300,
  [switch]$AcquireAuthorizedDirectMedia
)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$PipelineVersion = '0.1.0-poc'
$Now = (Get-Date).ToUniversalTime().ToString('o')

function Ensure-Directory([string]$Path) {
  if (-not (Test-Path -LiteralPath $Path)) { New-Item -ItemType Directory -Path $Path -Force | Out-Null }
}
function Get-SafeName([string]$Value) {
  $s = [regex]::Replace($Value, '[^A-Za-z0-9._-]', '_')
  if ([string]::IsNullOrWhiteSpace($s)) { return 'source' }
  return $s.Substring(0, [Math]::Min(80,$s.Length))
}
function Get-Tool([string]$Name) {
  $cmd = Get-Command $Name -ErrorAction SilentlyContinue
  if (-not $cmd) { throw "$Name.exe not found on PATH. Install FFmpeg and retry." }
  return $cmd.Source
}
function Invoke-JsonTool([string]$Exe, [string[]]$Arguments) {
  $lines = & $Exe @Arguments 2>&1
  if ($LASTEXITCODE -ne 0) { throw "$([IO.Path]::GetFileName($Exe)) failed: $($lines -join ' ')" }
  return (($lines | Out-String) | ConvertFrom-Json)
}
function Get-MediaInfo([string]$Path, [string]$Probe) {
  $j = Invoke-JsonTool $Probe @('-v','error','-show_format','-show_streams','-of','json',$Path)
  $v = @($j.streams | Where-Object { $_.codec_type -eq 'video' } | Select-Object -First 1)
  if ($v.Count -eq 0) { throw "No video stream detected: $Path" }
  $duration = 0.0
  if ($j.format.duration) { $duration = [double]::Parse([string]$j.format.duration,[Globalization.CultureInfo]::InvariantCulture) }
  return [pscustomobject]@{
    duration_seconds=$duration; width=$v[0].width; height=$v[0].height
    codec=$v[0].codec_name; frame_rate=$v[0].avg_frame_rate
    time_base=$v[0].time_base; format=$j.format.format_name
  }
}
function Get-Hash([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

if (-not (Test-Path -LiteralPath $ManifestPath)) {
  throw "Source manifest not found: $ManifestPath. Create sources.json using the documented record shape."
}
$manifest = Get-Content -LiteralPath $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($manifest -isnot [System.Array]) { throw 'sources.json must contain a JSON array.' }
Ensure-Directory $OutputRoot
$rawRoot = Join-Path $OutputRoot 'originals'
$chunkRoot = Join-Path $OutputRoot 'chunks'
$reportRoot = Join-Path $OutputRoot 'reports'
Ensure-Directory $rawRoot; Ensure-Directory $chunkRoot; Ensure-Directory $reportRoot

$ffmpeg = $null; $ffprobe = $null
if ($Mode -eq 'Process') { $ffmpeg=Get-Tool 'ffmpeg'; $ffprobe=Get-Tool 'ffprobe' }
$records = New-Object System.Collections.Generic.List[object]
$chunkRows = New-Object System.Collections.Generic.List[object]

foreach ($src in $manifest) {
  $id = [string]$src.sourceId
  if ([string]::IsNullOrWhiteSpace($id)) { $id = 'UNASSIGNED-' + [Guid]::NewGuid().ToString('N').Substring(0,8) }
  $safe = Get-SafeName $id
  $state = 'METADATA_ONLY'
  $local = [string]$src.localPath
  $url = [string]$src.directMediaUrl
  $rights = [bool]$src.acquisitionAuthorized
  $authority = [string]$src.authorityBasis
  $purpose = [string]$src.allowedPurpose
  $record = [ordered]@{
    schema_version='ow2-ingestion-poc-0.1'; pipeline_version=$PipelineVersion
    source_id=$id; title=[string]$src.title; source_page_url=[string]$src.sourcePageUrl
    source_media_url=$url; creator=[string]$src.creator
    discovered_at_utc=$Now; rights_disposition=$(if($rights -and $authority -and $purpose){'USER_ASSERTED_AUTHORIZED'}else{'UNKNOWN_BLOCKED'})
    authority_basis=$authority; allowed_purpose=$purpose
    acquisition_state='NOT_ATTEMPTED'; original_path=$null; original_sha256=$null
    media_metadata=$null; chunk_count=0; chunks=@(); errors=@()
  }

  try {
    if (-not $local -and $Mode -eq 'Process' -and $AcquireAuthorizedDirectMedia -and $rights -and $authority -and $purpose) {
      if (-not $url) { throw 'No directMediaUrl supplied.' }
      $uri = [Uri]$url
      if ($uri.Scheme -ne 'https') { throw 'Only HTTPS direct media URLs are accepted.' }
      if ($uri.Host -match '(^|\.)youtube\.com$|(^|\.)youtu\.be$') { throw 'YouTube watch/short URLs are metadata references, not direct media URLs; acquisition is blocked.' }
      $ext = [IO.Path]::GetExtension($uri.AbsolutePath)
      if ($ext -notmatch '^\.(mp4|mkv|mov|webm|m4v|avi)$') { throw 'Direct media URL must have a recognized video file extension.' }
      $local = Join-Path $rawRoot ($safe + $ext.ToLowerInvariant())
      if (Test-Path -LiteralPath $local) { throw "Refusing to overwrite existing original: $local" }
      $wc = New-Object Net.WebClient
      try { $wc.DownloadFile($uri,$local) } finally { $wc.Dispose() }
      $record.acquisition_state='DOWNLOADED_DIRECT_URL'
    } elseif (-not $local) {
      $record.acquisition_state='BLOCKED_OR_NOT_REQUESTED'
    }

    if ($Mode -eq 'Process' -and $local -and (-not $rights -or -not $authority -or -not $purpose)) { throw 'Processing blocked: local-file ownership is not rights clearance. Set acquisitionAuthorized=true and provide authorityBasis and allowedPurpose.' }
    if ($local -and (Test-Path -LiteralPath $local -PathType Leaf)) {
      if ($Mode -eq 'Inventory') {
        $record.acquisition_state='LOCAL_FILE_DISCOVERED'
      } else {
        $info=Get-MediaInfo $local $ffprobe
        $hash=Get-Hash $local
        $record.original_path=(Resolve-Path -LiteralPath $local).Path
        $record.original_sha256=$hash
        $record.media_metadata=$info
        $record.acquisition_state='LOCAL_OR_AUTHORIZED_BYTES_READY'
        $dest=Join-Path $chunkRoot $safe
        Ensure-Directory $dest
        $pattern=Join-Path $dest ($safe + '_chunk_%05d.mp4')
        $args=@('-hide_banner','-loglevel','error','-nostdin','-i',$local,'-map','0','-c','copy','-f','segment','-segment_time',[string]$TargetChunkSeconds,'-reset_timestamps','0','-segment_format','mp4',$pattern)
        & $ffmpeg @args
        if ($LASTEXITCODE -ne 0) { throw "ffmpeg segmenter exit code $LASTEXITCODE" }
        $files=@(Get-ChildItem -LiteralPath $dest -Filter ($safe + '_chunk_*.mp4') -File | Sort-Object Name)
        $ordinal=0
        foreach ($f in $files) {
          $ordinal++
          $ci=Get-MediaInfo $f.FullName $ffprobe
          $chash=Get-Hash $f.FullName
          $chunk=[ordered]@{
            chunk_id=('{0}_chunk_{1:D5}' -f $safe,$ordinal)
            source_id=$id; chunk_ordinal=$ordinal; file_name=$f.Name
            sha256=$chash; byte_size=$f.Length
            duration_seconds=$ci.duration_seconds; width=$ci.width; height=$ci.height
            codec=$ci.codec; timestamp_policy='FFMPEG_SEGMENT_COPY_RESET_TIMESTAMPS_0'
            ownership_status='PROVISIONAL_TIME_SEGMENT_NOT_CANONICAL_FRAME_ORDINAL_OWNERSHIP'
            target_chunk_seconds=$TargetChunkSeconds; pipeline_version=$PipelineVersion
          }
          $chunkRows.Add([pscustomobject]$chunk)
          $record.chunks += [pscustomobject]$chunk
          if ($BackupRoot) {
            if (-not (Test-Path -LiteralPath $BackupRoot -PathType Container)) { throw "BackupRoot does not exist; refusing to claim backup: $BackupRoot" }
            $backupVideoDir=Join-Path $BackupRoot $safe
            Ensure-Directory $backupVideoDir
            Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $backupVideoDir $f.Name) -ErrorAction Stop
            $backupHash=Get-Hash (Join-Path $backupVideoDir $f.Name)
            if ($backupHash -ne $chash) { throw "Backup hash mismatch for $($f.Name)" }
            $chunk.backup_path=Join-Path $backupVideoDir $f.Name
            $chunk.backup_sha256=$backupHash
          }
        }
        $record.chunk_count=$files.Count
        if ($BackupRoot) { $record.backup_state='COPIED_AND_SHA256_VERIFIED' }
        else { $record.backup_state='NOT_CONFIGURED' }
        $record.acquisition_state='PROCESSED'
      }
    } elseif ($local) {
      throw "Local file does not exist: $local"
    }
  } catch {
    $record.errors=@([string]$_.Exception.Message)
    $record.acquisition_state='ERROR_OR_BLOCKED'
  }
  $records.Add([pscustomobject]$record)
}

$records | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $reportRoot 'source_manifest_results.json') -Encoding UTF8
$chunkRows | Export-Csv -LiteralPath (Join-Path $reportRoot 'chunk_inventory.csv') -NoTypeInformation -Encoding UTF8
$summary=[pscustomobject]@{
  generated_at_utc=$Now; pipeline_version=$PipelineVersion; mode=$Mode
  source_count=$records.Count; processed_count=@($records|Where-Object{$_.acquisition_state -eq 'PROCESSED'}).Count
  metadata_only_count=@($records|Where-Object{$_.acquisition_state -in @('METADATA_ONLY','BLOCKED_OR_NOT_REQUESTED','LOCAL_FILE_DISCOVERED')}).Count
  error_or_blocked_count=@($records|Where-Object{$_.acquisition_state -eq 'ERROR_OR_BLOCKED'}).Count
  chunk_count=$chunkRows.Count; target_chunk_seconds=$TargetChunkSeconds
  backup_root=$(if($BackupRoot){$BackupRoot}else{$null})
  limitation='POC segmentation is keyframe/stream-copy based; chunk ownership is not yet canonical frame-ordinal ownership. No semantic labels or annotations are inferred.'
}
$summary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $reportRoot 'run_summary.json') -Encoding UTF8
Write-Host ($summary | ConvertTo-Json -Depth 4)
Write-Host "Reports: $reportRoot"
