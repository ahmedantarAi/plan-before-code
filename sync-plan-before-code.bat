@echo off
setlocal
rem Mirrors the plan-before-code skill (folder next to this file) into each tool's global skills folder.
rem Always edit the source folder here and re-run this script so ~/.gemini/config/skills and ~/.agents/skills never drift.
set "SRC=%~dp0plan-before-code"
if not exist "%SRC%\SKILL.md" (echo SKILL.md not found in "%SRC%" & exit /b 1)
set "ERR=0"
for %%D in ("%USERPROFILE%\.agents\skills" "%USERPROFILE%\.gemini\config\skills" "%USERPROFILE%\.claude\skills") do (
  robocopy "%SRC%" "%%~D\plan-before-code" /MIR /NFL /NDL /NJH /NJS /NP >nul
  if errorlevel 8 (
    echo FAILED: %%~D
    set "ERR=1"
  ) else (
    echo OK: %%~D\plan-before-code
  )
)
if "%ERR%"=="0" (
  echo Done. Reload skills in each tool, then check its skills list.
) else (
  echo Done with errors. Check paths and permissions above.
)
exit /b %ERR%
