@echo off
setlocal

rem Define variables
set "outputExe=LockScreen_Standalone.exe"
set "tempDir=temp"

rem Create temporary directory
if not exist "%tempDir%" mkdir "%tempDir%"

rem Copy necessary files
copy "LockScreen.ps1" "%tempDir%"
if exist "Images" xcopy "Images" "%tempDir%\Images" /E /I /Y

rem Create start script
 echo @echo off > "%tempDir%\start.bat"
 echo powershell -ExecutionPolicy Bypass -File "%%~dp0LockScreen.ps1" >> "%tempDir%\start.bat"
 echo exit >> "%tempDir%\start.bat"

rem Create IExpress configuration file
echo [Version] > "%tempDir%\config.sed"
echo Class=IEXPRESS >> "%tempDir%\config.sed"
echo SEDVersion=3 >> "%tempDir%\config.sed"
echo [Options] >> "%tempDir%\config.sed"
echo PackagePurpose=InstallApp >> "%tempDir%\config.sed"
echo ShowInstallProgramWindow=0 >> "%tempDir%\config.sed"
echo HideExtractAnimation=1 >> "%tempDir%\config.sed"
echo UseLongFileName=0 >> "%tempDir%\config.sed"
echo InsideCompressed=0 >> "%tempDir%\config.sed"
echo CAB_FixedSize=0 >> "%tempDir%\config.sed"
echo CAB_ResvCodeSigning=0 >> "%tempDir%\config.sed"
echo RebootMode=N >> "%tempDir%\config.sed"
echo InstallPrompt= >> "%tempDir%\config.sed"
echo DisplayLicense= >> "%tempDir%\config.sed"
echo FinishMessage=海洋水族馆锁屏已启动 >> "%tempDir%\config.sed"
echo TargetName=%%TargetName%% >> "%tempDir%\config.sed"
echo FriendlyName=海洋水族馆锁屏 >> "%tempDir%\config.sed"
echo AppLaunched=start.bat >> "%tempDir%\config.sed"
echo PostInstallCmd= >> "%tempDir%\config.sed"
echo AdminQuietInstCmd= >> "%tempDir%\config.sed"
echo UserQuietInstCmd= >> "%tempDir%\config.sed"
echo SourceFiles=SourceFiles >> "%tempDir%\config.sed"
echo [Strings] >> "%tempDir%\config.sed"
echo InstallPrompt= >> "%tempDir%\config.sed"
echo DisplayLicense= >> "%tempDir%\config.sed"
echo FinishMessage=海洋水族馆锁屏已启动 >> "%tempDir%\config.sed"
echo TargetName=LockScreen_Standalone.exe >> "%tempDir%\config.sed"
echo FriendlyName=海洋水族馆锁屏 >> "%tempDir%\config.sed"
echo AppLaunched=start.bat >> "%tempDir%\config.sed"
echo PostInstallCmd= >> "%tempDir%\config.sed"
echo AdminQuietInstCmd= >> "%tempDir%\config.sed"
echo UserQuietInstCmd= >> "%tempDir%\config.sed"
echo [SourceFiles] >> "%tempDir%\config.sed"
echo SourceFiles0=%CD%\temp >> "%tempDir%\config.sed"
echo [SourceFiles0] >> "%tempDir%\config.sed"
echo LockScreen.ps1=0 >> "%tempDir%\config.sed"
echo start.bat=0 >> "%tempDir%\config.sed"

rem Add image files
if exist "%tempDir%\Images" (
    for /r "%tempDir%\Images" %%f in (*) do (
        set "relativePath=%%f"
        setlocal enabledelayedexpansion
        set "relativePath=!relativePath:%tempDir%=!"
        set "relativePath=!relativePath:\=/!"
        echo Images!relativePath!=0 >> "%tempDir%\config.sed"
        endlocal
    )
)

rem Run IExpress
iexpress /N /Q /M "%tempDir%\config.sed"

rem Move output file
if exist "LockScreen_Standalone.exe" (
    move /Y "LockScreen_Standalone.exe" "%outputExe%"
    echo Self-extracting executable created: %outputExe%
) else (
    echo Failed to create executable, please check error messages
)

rem Clean up
del /S /Q "%tempDir%" 2>nul
rmdir /S /Q "%tempDir%" 2>nul

echo Done!
pause
