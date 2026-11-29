@echo off
cd /d "%~dp0"
if exist "%~dp0desktop\LocalCodeDesktop\dist\LocalCode.exe" (
    start "" "%~dp0desktop\LocalCodeDesktop\dist\LocalCode.exe"
) else if exist "%~dp0desktop\LocalCodeDesktop\bin\Release\net9.0-windows\LocalCode.exe" (
    start "" "%~dp0desktop\LocalCodeDesktop\bin\Release\net9.0-windows\LocalCode.exe"
) else (
    start "" pythonw "%~dp0launcher.pyw"
)
