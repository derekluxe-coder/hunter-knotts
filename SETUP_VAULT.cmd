@echo off
title Vault setup - Hunter-Knotts research sites (one time, ~2 minutes)
cd /d C:\Users\derek\hunter-knotts
echo.
echo  This stores your four site logins in Windows Credential Manager,
echo  typed BY YOU with the password hidden as you type. Nothing is sent
echo  anywhere; this is what lets the research browser re-login itself.
echo.
echo  NOTES:
echo   - Ancestry: use the derek@derekmhunter.com account.
echo   - If you sign in with GOOGLE for a site, just press Enter twice to
echo     skip it (empty input stores nothing) - or set a direct password
echo     on that account first, then run this again.
echo.
for %%S in (familysearch ancestry fold3 newspapers) do (
  echo ================= %%S =================
  tools\venv\Scripts\python.exe tools\vault.py set %%S
  echo.
)
echo ============================================================
echo  Done. Whatever you entered is stored; sites you skipped are unchanged.
echo  The browser will now re-login itself whenever a site logs out.
echo ============================================================
pause
