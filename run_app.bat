@echo off
REM Vidya Open (KP26 Research Lab) - Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) (ORCID https://orcid.org/0009-0008-5261-043X)
REM Conducted independently; not an official Brunel University London project.
REM Licence: AGPL-3.0-only (code). Starts the app on this computer. Needs Python 3. Stop it with Ctrl+C.
cd /d "%~dp0"
echo Vidya Open is starting. Open http://localhost:8000 in your browser. Press Ctrl+C here to stop.
python -m http.server 8000 -d app
