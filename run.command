#!/bin/bash
# Mac: double click this file (first time: right click > Open). Linux: bash run.command
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Install Python 3 from python.org first"; read -r; exit 1; }
python3 -m pip install --quiet playwright
echo "1) YC hiring companies   2) Google Maps businesses"
read -r -p "Choose 1 or 2: " M
if [ "$M" = "1" ]; then
  read -r -p "City (e.g. Bengaluru, San Francisco): " C
  python3 yc_finder.py --location "$C" --hiring
else
  read -r -p "What businesses? (e.g. real estate agency): " Q
  read -r -p "Areas, comma separated (e.g. Dubai Marina, Deira): " A
  python3 maps_scraper.py --query "$Q" --areas "$A" --max 150
fi
read -r -p "Done. Press Enter to close."
