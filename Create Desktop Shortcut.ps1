# MotaVai File Organizer - Shortcut Creator
# Creates a desktop shortcut for easy access

$WScriptShell = New-Object -ComObject WScript.Shell
$Desktop = [System.Environment]::GetFolderPath('Desktop')
$ShortcutPath = "$Desktop\MotaVai File Organizer.lnk"
$TargetPath = "$PSScriptRoot\MotaVai File Organizer.vbs"

$Shortcut = $WScriptShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $TargetPath
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.Description = "MotaVai File Organizer - AI-Powered Media Management"
$Shortcut.Save()

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Shortcut Created Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Desktop shortcut created:" -ForegroundColor Yellow
Write-Host "  $ShortcutPath" -ForegroundColor White
Write-Host ""
Write-Host "Double-click the shortcut to launch" -ForegroundColor Green
Write-Host "MotaVai File Organizer!" -ForegroundColor Cyan
Write-Host ""
pause
