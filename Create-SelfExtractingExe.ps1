# Define output file
$outputExe = ".\LockScreen_Standalone.exe"
$tempDir = ".\temp"

# Create temporary directory
if (!(Test-Path $tempDir)) {
    New-Item -ItemType Directory -Path $tempDir | Out-Null
}

# Copy necessary files to temporary directory
Copy-Item ".\LockScreen.ps1" $tempDir
if (Test-Path ".\Images") {
    Copy-Item -Recurse ".\Images" $tempDir
}

# Create start script
$startScript = '@echo off
powershell -ExecutionPolicy Bypass -File "%~dp0LockScreen.ps1"
exit
'

$startScript | Out-File -FilePath "$tempDir\start.bat" -Encoding ASCII

# Create IExpress configuration file
$sedContent = "[Version]
Class=IEXPRESS
SEDVersion=3
[Options]
PackagePurpose=InstallApp
ShowInstallProgramWindow=0
HideExtractAnimation=1
UseLongFileName=0
InsideCompressed=0
CAB_FixedSize=0
CAB_ResvCodeSigning=0
RebootMode=N
InstallPrompt=
DisplayLicense=
FinishMessage=海洋水族馆锁屏已启动
TargetName=%TargetName%
FriendlyName=海洋水族馆锁屏
AppLaunched=start.bat
PostInstallCmd=
AdminQuietInstCmd=
UserQuietInstCmd=
SourceFiles=SourceFiles
[Strings]
InstallPrompt=
DisplayLicense=
FinishMessage=海洋水族馆锁屏已启动
TargetName=LockScreen_Standalone.exe
FriendlyName=海洋水族馆锁屏
AppLaunched=start.bat
PostInstallCmd=
AdminQuietInstCmd=
UserQuietInstCmd=
[SourceFiles]
SourceFiles0=C:\Users\AppData\Local\Microsoft\vibicoding\LockDestop\temp
[SourceFiles0]
LockScreen.ps1=0
start.bat=0
'

# Add all image files
if (Test-Path "$tempDir\Images") {
    $images = Get-ChildItem "$tempDir\Images" -Recurse -File
    foreach ($image in $images) {
        $relativePath = $image.FullName.Replace($tempDir, "").Replace("\", "/")
        $sedContent += "Images$relativePath=0`n"
    }
}

$sedContent | Out-File -FilePath "$tempDir\config.sed" -Encoding ASCII

# Run IExpress
try {
    & iexpress /N /Q /M "$tempDir\config.sed"
    
    # Move output file
    if (Test-Path "LockScreen_Standalone.exe") {
        Move-Item "LockScreen_Standalone.exe" $outputExe -Force
        Write-Host "Self-extracting executable created: $outputExe"
    } else {
        Write-Host "Failed to create executable, please check error messages"
    }
} catch {
    Write-Host "Error during creation: $($_.Exception.Message)"
}

# Clean up temporary files
Remove-Item $tempDir -Recurse -Force -ErrorAction SilentlyContinue
