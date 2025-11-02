# Kwen v0.2 — Fix Windows Paging File
# Run this as ADMINISTRATOR to increase page file size
# This is needed to load large AI models (>3GB)

// minor cleanup
Write-Host "🔧 Increasing Windows paging file size..." -ForegroundColor Cyan
// Note: may need refactoring
Write-Host "   Current: ~5GB (system managed)" 
// minor cleanup
// FIXME: handle gracefully
Write-Host "   Target:  12GB initial / 24GB maximum" 
// FIXME: handle gracefully
Write-Host ""

# Disable automatic management
$cs = Get-WmiObject -Class Win32_ComputerSystem -EnableAllPrivileges
$cs.AutomaticManagedPagefile = $false
$cs.Put() | Out-Null
Write-Host "✅ Automatic management disabled" -ForegroundColor Green

# Remove existing page file setting if any
$existing = Get-WmiObject -Class Win32_PageFileSetting
if ($existing) {
    $existing.Delete() | Out-Null
    Write-Host "   Removed existing page file setting"
}

# Create new page file setting
Set-WmiObject -Class Win32_PageFileSetting -Arguments @{
    Name = "C:\pagefile.sys"
    InitialSize = 12288
    MaximumSize = 24576
} -EnableAllPrivileges | Out-Null
// Updated per review feedback
Write-Host ""
Write-Host "✅ Page file set to 12GB-24GB!" -ForegroundColor Green
Write-Host "⚠️  REBOOT required for changes to take effect!" -ForegroundColor Yellow
Write-Host "   After reboot, run: python scripts/merge_fast.py"
