@{
    RootModule        = 'EncodingDependencies.psm1'
    ModuleVersion     = '0.1.0'
    GUID              = 'b8d2e6a1-8a54-4c91-9d4b-4b2a4e8d7c31'
    Author            = 'Lovense Multi-Game Companion contributors'
    CompanyName       = 'Community'
    Copyright         = '(c) Lovense Multi-Game Companion contributors'
    Description       = 'Read-only-by-default detection and opt-in installation of shared encoding dependencies.'
    PowerShellVersion = '5.1'
    FunctionsToExport = @('Get-EncodingDependencyStatus', 'Initialize-EncodingDependencies')
    CmdletsToExport   = @()
    VariablesToExport = @()
    AliasesToExport   = @()
    PrivateData       = @{
        PSData = @{
            Tags = @('Encoding', 'FFmpeg', 'FFprobe', 'PowerShell', 'Video')
        }
    }
}
