# install_shortcut.ps1 - Adds Desktop and Start Menu shortcuts for the
# built StickyTasks.exe.
#
# $PSScriptRoot always resolves relative to *this script's own location*,
# so the shortcuts are correct no matter where the sticky-widget folder
# was cloned/moved/renamed to - there's nothing hardcoded to one machine.

$exePath = Join-Path $PSScriptRoot "dist\StickyTasks.exe"

if (-not (Test-Path $exePath)) {
    Write-Host "Couldn't find dist\StickyTasks.exe next to this script." -ForegroundColor Red
    Write-Host "Run build.bat first to build it, then run this script again."
    exit 1
}

$desktop   = [Environment]::GetFolderPath("Desktop")
$startMenu = Join-Path ([Environment]::GetFolderPath("StartMenu")) "Programs"
$targets = @(
    (Join-Path $desktop   "Sticky Tasks.lnk"),
    (Join-Path $startMenu "Sticky Tasks.lnk")
)

$shell = New-Object -ComObject WScript.Shell
foreach ($linkPath in $targets) {
    $shortcut = $shell.CreateShortcut($linkPath)
    $shortcut.TargetPath       = $exePath
    $shortcut.WorkingDirectory = Split-Path $exePath -Parent
    # The exe carries its own icon (baked in at build time via --icon), so
    # the shortcut just points at index 0 of the exe itself - no separate
    # .ico file needs to travel with it.
    $shortcut.IconLocation     = "$exePath,0"
    $shortcut.Description      = "Sticky Tasks - a tiny sticky note that lives on your desktop"
    $shortcut.Save()
    Write-Host "Created: $linkPath"
}

Write-Host ""
Write-Host "Sticky Tasks is ready - find it on your Desktop or in the Start Menu."
