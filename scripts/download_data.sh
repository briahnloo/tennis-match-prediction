#!/usr/bin/env bash
# Download ATP match files from Jeff Sackmann's tennis_atp repository
# (https://github.com/JeffSackmann/tennis_atp, CC BY-NC-SA 4.0) into tennis_atp/data/raw/.
set -euo pipefail
dest="tennis_atp/data/raw"
mkdir -p "$dest"
for year in $(seq "${1:-2015}" "${2:-2024}"); do
  curl -fsSL -o "$dest/atp_matches_${year}.csv" \
    "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master/atp_matches_${year}.csv"
  echo "atp_matches_${year}.csv"
done
