@echo off
REM 婵咪/媛咪 错题快速入库（路径 A）— 供 Hermes skill 或手动调用
setlocal
if "%DDER_ROOT%"=="" set DDER_ROOT=%~dp0..\..
if "%~3"=="" (
  echo Usage: ingest-mistake.bat PERSON SUBJECT "错题正文"
  echo Example: ingest-mistake.bat 婵咪 数学 "因式分解算错"
  exit /b 1
)
C:\src\depot_tools\python3.bat "%DDER_ROOT%\scripts\mistake_pipeline.py" ^
  --actor hermes --person %1 --subject %2 --text %~3
endlocal
