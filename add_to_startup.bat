@echo off
:: Adds proxy_toggle to Windows startup so it runs automatically when you log in.
set SCRIPT=%~dp0proxy_toggle.pyw
set STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT=%STARTUP%\ProxyToggle.vbs

echo Set oShell = CreateObject("WScript.Shell") > "%SHORTCUT%"
echo oShell.Run "pythonw ""%SCRIPT%""", 0, False >> "%SHORTCUT%"

echo.
echo Startup entry added! Proxy Toggle will now launch silently at login.
echo To remove it, delete: %SHORTCUT%
pause
