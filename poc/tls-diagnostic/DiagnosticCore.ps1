# DiagnosticCore.ps1
# Pure formatting and strict-policy helpers for the Lovense PC TLS diagnostic.
# Compatible with Windows PowerShell 5.1 / .NET Framework. No network or device I/O.

function New-DiagnosticResult {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Stage,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Status,

        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Message,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [hashtable]$Details = @{}
    )

    if ($null -eq $Details) {
        $Details = @{}
    }

    [pscustomobject]@{
        Stage   = $Stage
        Status  = $Status
        Message = $Message
        Details = $Details
    }
}

function Test-CertificatePolicy {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [System.Net.Security.SslPolicyErrors]$Errors
    )

    # Fail closed: do not mask, whitelist, or reinterpret any policy flag.
    return ($Errors -eq [System.Net.Security.SslPolicyErrors]::None)
}

function Get-CertificateSummary {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [System.Security.Cryptography.X509Certificates.X509Certificate2]$Certificate,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [System.Security.Cryptography.X509Certificates.X509Chain]$Chain,

        [Parameter(Mandatory = $true)]
        [System.Net.Security.SslPolicyErrors]$Errors
    )

    $chainStatus = @()
    if ($null -eq $Chain) {
        $chainStatus = @('NOT_AVAILABLE')
    }
    else {
        foreach ($entry in @($Chain.ChainStatus)) {
            $statusName = [string]$entry.Status
            $information = [string]$entry.StatusInformation
            if (-not [string]::IsNullOrWhiteSpace($information)) {
                $chainStatus += ('{0}: {1}' -f $statusName, $information.Trim())
            }
            else {
                $chainStatus += $statusName
            }
        }
    }

    $policyText = [string]$Errors
    $hostnameStatus = 'ACCEPTED'
    if ($Errors -ne [System.Net.Security.SslPolicyErrors]::None) {
        $hostnameStatus = 'REJECTED'
    }

    if ($null -eq $Certificate) {
        return [pscustomobject]@{
            CertificatePresent        = $false
            Subject                   = $null
            Issuer                    = $null
            SubjectAlternativeNames   = @()
            NotBeforeUtc              = $null
            NotAfterUtc               = $null
            ChainStatus               = @($chainStatus)
            PolicyErrors              = $policyText
            HostnameValidationStatus  = 'NOT_AVAILABLE'
        }
    }

    $sans = New-Object 'System.Collections.Generic.List[string]'
    foreach ($extension in @($Certificate.Extensions)) {
        if ($extension -and $extension.Oid -and $extension.Oid.Value -eq '2.5.29.17') {
            # X509Extension.Format is available on .NET Framework. Extract only
            # DNS SAN entries; do not infer SANs from the subject/CN.
            $formatted = $extension.Format($true)
            foreach ($line in ($formatted -split "\r?\n")) {
                if ($line -match '^\s*DNS Name\s*=\s*(.+?)\s*$') {
                    $dnsName = $Matches[1].Trim()
                    if ($dnsName.Length -gt 0 -and -not $sans.Contains($dnsName)) {
                        $sans.Add($dnsName)
                    }
                }
            }
        }
    }

    $culture = [System.Globalization.CultureInfo]::InvariantCulture
    $utcStyle = [System.Globalization.DateTimeStyles]::AssumeLocal
    $notBeforeUtc = $Certificate.NotBefore.ToUniversalTime().ToString('o', $culture)
    $notAfterUtc = $Certificate.NotAfter.ToUniversalTime().ToString('o', $culture)

    [pscustomobject]@{
        CertificatePresent        = $true
        Subject                   = $Certificate.Subject
        Issuer                    = $Certificate.Issuer
        SubjectAlternativeNames   = @($sans.ToArray())
        NotBeforeUtc              = $notBeforeUtc
        NotAfterUtc               = $notAfterUtc
        ChainStatus               = @($chainStatus)
        PolicyErrors              = $policyText
        HostnameValidationStatus  = $hostnameStatus
    }
}
