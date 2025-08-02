@echo off
REM Remove any C: drive Python from PATH
set PATH=%PATH:C:\Users\%USERNAME%\AppData\Local\Programs\Python\;=%
set PATH=%PATH:C:\Python*\;=%
REM Set D: drive Python as primary
set PATH=D:\Python312;D:\Python312\Scripts;%PATH%
REM Force all temp operations to D: drive
set TEMP=D:\ANDY-Agent\temp_assets
set TMP=D:\ANDY-Agent\temp_assets
set TMPDIR=D:\ANDY-Agent\temp_assets
D:\Python312\python.exe %*
