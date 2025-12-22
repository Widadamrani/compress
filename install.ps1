# Install script for video compressor dependencies
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath
Write-Host "Installing dependencies from: $PWD" -ForegroundColor Cyan
pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "`nInstallation successful!" -ForegroundColor Green
    Write-Host "You can now run: python app.py" -ForegroundColor Yellow
} else {
    Write-Host "`nInstallation failed. Please check the error messages above." -ForegroundColor Red
    exit 1
}

