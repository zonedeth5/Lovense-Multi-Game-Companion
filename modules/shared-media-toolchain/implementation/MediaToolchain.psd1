@{
    RootModule = 'MediaToolchain.psm1'
    ModuleVersion = '0.1.0'
    GUID = 'b28e4d11-0b18-4c5f-9f6a-9b4b82a0d2f1'
    Author = 'Lovense Multi-Game Companion contributors'
    CompanyName = 'Community'
    Copyright = '(c) 2026'
    Description = 'Reusable local media encoding/decoding dependency discovery and installation.'
    PowerShellVersion = '5.1'
    FunctionsToExport = @('Get-MediaToolchainStatus', 'Get-MediaEncoderInventory', 'Install-MediaToolchain')
    CmdletsToExport = @()
    VariablesToExport = @()
    AliasesToExport = @()
    PrivateData = @{
        PSData = @{
            Tags = @('Media', 'FFmpeg', 'Encoding', 'Decoding', 'PowerShell')
            ProjectUri = 'https://github.com/zonedeth5/Lovense-Multi-Game-Companion/tree/feature/shared-media-toolchain/modules/shared-media-toolchain'
        }
    }
}
