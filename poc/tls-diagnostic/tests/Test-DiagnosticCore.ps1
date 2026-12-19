$ErrorActionPreference = "Stop"

$script:Assertions = 0

function Assert-True {
    param([bool]$Condition, [string]$Message)
    $script:Assertions++
    if (-not $Condition) { throw "ASSERT TRUE FAILED: $Message" }
}

function Assert-False {
    param([bool]$Condition, [string]$Message)
    $script:Assertions++
    if ($Condition) { throw "ASSERT FALSE FAILED: $Message" }
}

function Assert-Equal {
    param([object]$Expected, [object]$Actual, [string]$Message)
    $script:Assertions++
    if ($Expected -ne $Actual) {
        throw "ASSERT EQUAL FAILED: $Message; expected=[$Expected], actual=[$Actual]"
    }
}

function Assert-HasProperty {
    param([object]$Value, [string]$Name, [string]$Message)
    $script:Assertions++
    if ($null -eq $Value -or $null -eq $Value.PSObject.Properties[$Name]) {
        throw "ASSERT PROPERTY FAILED: $Message; missing [$Name]"
    }
}

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$corePath = Join-Path $root "DiagnosticCore.ps1"
if (-not (Test-Path -LiteralPath $corePath -PathType Leaf)) {
    throw "RED EXPECTED: DiagnosticCore.ps1 does not exist yet."
}
. $corePath

# Stable result shape and status values.
$result = New-DiagnosticResult -Stage "TLS" -Status "FAIL" -Message "synthetic failure" -Details @{ reason = "policy" }
Assert-Equal "TLS" $result.Stage "result stage"
Assert-Equal "FAIL" $result.Status "result status"
Assert-Equal "synthetic failure" $result.Message "result message"
Assert-Equal "policy" $result.Details.reason "result details"

# Strict certificate policy: only None is accepted.
$none = [System.Net.Security.SslPolicyErrors]::None
Assert-True (Test-CertificatePolicy -Errors $none) "SslPolicyErrors.None must be accepted"

$policyErrors = @(
    [System.Net.Security.SslPolicyErrors]::RemoteCertificateNotAvailable,
    [System.Net.Security.SslPolicyErrors]::RemoteCertificateNameMismatch,
    [System.Net.Security.SslPolicyErrors]::RemoteCertificateChainErrors,
    ([System.Net.Security.SslPolicyErrors]::RemoteCertificateNameMismatch -bor
     [System.Net.Security.SslPolicyErrors]::RemoteCertificateChainErrors)
)
foreach ($policyError in $policyErrors) {
    Assert-False (Test-CertificatePolicy -Errors $policyError) "non-empty policy error [$policyError] must be rejected"
}

# Absent certificate is represented explicitly and never treated as valid.
$absent = Get-CertificateSummary -Certificate $null -Chain $null -Errors ([System.Net.Security.SslPolicyErrors]::RemoteCertificateNotAvailable)
Assert-Equal $false $absent.CertificatePresent "absent certificate marker"
Assert-Equal "NOT_AVAILABLE" $absent.HostnameValidationStatus "absent certificate hostname status"
Assert-HasProperty $absent "ChainStatus" "absent certificate chain status is represented"
Assert-HasProperty $absent "PolicyErrors" "absent certificate policy errors are represented"

# Embedded synthetic certificate: metadata formatting only; it is not trusted and
# must never be used as a trust root or as evidence about the Lovense endpoint.
$certificateBytes = [Convert]::FromBase64String("MIIDBTCCAe2gAwIBAgIUE8tpncLefHDNCyB+UZYXTI0FaUMwDQYJKoZIhvcNAQELBQAwIjEgMB4GA1UEAwwXZGlhZ25vc3RpYy10ZXN0LmV4YW1wbGUwHhcNMjUwMTAxMDAwMDAwWhcNMzAwMTAxMDAwMDAwWjAiMSAwHgYDVQQDDBdkaWFnbm9zdGljLXRlc3QuZXhhbXBsZTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBANEiAyXuAv2HYMwPpkI9bnH9m4LY5uS6+jte43uRnZhssI5sKVWf5NA7yE5a5lr3BhO0gs8YsVJo7kPqNzpO4sRYJE2rHGhTsDIPSCxxXwWJ+Wd8ZXEG4AV77s5vtId7MzIlV9aLoVq7EhRQLRB8eDa30vj13iPP01LbpgYpsR8nGLr4gF/JbDsu9k1TbI+Q5L7KMN7c598O97hA3qPj6gLJTAQecgRCf+VU5sLH0AKtkBfiANL8HX6maJEBPtounq94QRBWzZXia5OU8oPQr9RWDC6kkXEs+M1LoT8grzVSq6bd5z4/qsg+jT1hnVCTDYDBUpSSzcoupGLlUY9o0lsCAwEAAaMzMDEwLwYDVR0RBCgwJoIXZGlhZ25vc3RpYy10ZXN0LmV4YW1wbGWCC2FsdC5leGFtcGxlMA0GCSqGSIb3DQEBCwUAA4IBAQA3TP9S2pt2AzdHs/TzoTdUeVJoO8i0mS83aOwUB57HUm4HLjsjmOGDTWiHfQOigfhHqIE8A/5jRlQMHiCD6EY9g3uKwEEYebeACSHZHvnMPghw6JfxcGW+GxPJicH5BqrS0vtSHk02p3NlEoPhECphZV0vJEejhCr8mR8JAYZhhQN1gE24aQ9C6e+DejOLMf8lr90b7KG4J2MxzepO/RMm3h8esRrz/qv882QCvxB8X2s2OPunc7HfB7LHIyyyGuXGSZyYD94y3u/90UDpno3y0SLLD3v+ZXHOPEp3MoTveCWH9u8PgVaUyrDx+qqLhW8TbUSCC5PjBU7ntKrUwi20")
$certificate = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2 -ArgumentList (,$certificateBytes)
$chain = New-Object System.Security.Cryptography.X509Certificates.X509Chain
try {
    $summary = Get-CertificateSummary -Certificate $certificate -Chain $chain -Errors ([System.Net.Security.SslPolicyErrors]::RemoteCertificateChainErrors)
    Assert-Equal $true $summary.CertificatePresent "certificate-present marker"
    Assert-True ($summary.Subject -like "*diagnostic-test.example*") "certificate subject formatting"
    Assert-True ($summary.Issuer -like "*diagnostic-test.example*") "certificate issuer formatting"
    Assert-True (@($summary.SubjectAlternativeNames) -contains "diagnostic-test.example") "SAN contains primary DNS name"
    Assert-True (@($summary.SubjectAlternativeNames) -contains "alt.example") "SAN contains alternate DNS name"
    Assert-True (-not [string]::IsNullOrWhiteSpace([string]$summary.NotBeforeUtc)) "not-before timestamp formatting"
    Assert-True (-not [string]::IsNullOrWhiteSpace([string]$summary.NotAfterUtc)) "not-after timestamp formatting"
    Assert-HasProperty $summary "ChainStatus" "certificate chain status is represented"
    Assert-HasProperty $summary "PolicyErrors" "certificate policy errors are represented"
    Assert-Equal "REJECTED" $summary.HostnameValidationStatus "non-empty policy errors remain rejected"
}
finally {
    if ($null -ne $chain) { $chain.Dispose() }
    if ($null -ne $certificate) { $certificate.Dispose() }
}

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
