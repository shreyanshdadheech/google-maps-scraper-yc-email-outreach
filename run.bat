@echo off
cd /d %~dp0
python -m pip install --quiet playwright
echo 1) YC hiring companies   2) Google Maps businesses
set /p M=Choose 1 or 2:
if "%M%"=="1" (
  set /p C=City ^(e.g. Bengaluru, San Francisco^):
  call python yc_finder.py --location "%%C%%" --hiring
) else (
  set /p Q=What businesses? ^(e.g. real estate agency^):
  set /p A=Areas, comma separated ^(e.g. Dubai Marina, Deira^):
  call python maps_scraper.py --query "%%Q%%" --areas "%%A%%" --max 150
)
pause
