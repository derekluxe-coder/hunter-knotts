@echo off
rem Research browser, CLEAN launch: no debugging port, no automation flags.
rem Use this to sign in to sites BY HAND when an anti-bot wall appears.
rem Automation attaches later to the same profile (browser_start) with the
rem session already trusted.
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --user-data-dir="C:\Users\derek\hunter-knotts\tools\browser-profile" --no-first-run --no-default-browser-check --window-size=1300,1900 "https://www.fold3.com/login"
