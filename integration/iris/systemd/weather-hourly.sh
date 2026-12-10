#!/bin/bash
set -euo pipefail
cd /home/deploy/holiday-rush/native-weather
stage=$(mktemp -d)
trap 'rm -f "$stage/forecast.csv" "$stage/receipt.json"; rmdir "$stage"' EXIT
python3 weather_batch.py --output "$stage/forecast.csv" > "$stage/receipt.json"
sha=$(sha256sum "$stage/forecast.csv" | cut -d' ' -f1)
target="/external/holiday-rush-weather/inbox/hourly-${sha}.csv"
if ! docker exec sco-ce-setup-sco-1 test -f "$target"; then
  docker exec -i sco-ce-setup-sco-1 sh -c 'set -e; umask 022; cat > "$1.tmp"; mv "$1.tmp" "$1"' sh "$target" < "$stage/forecast.csv"
fi
docker exec sco-ce-setup-sco-1 test -s "$target"
cp "$stage/receipt.json" /home/deploy/holiday-rush/logs/weather-hourly-latest.json
cat "$stage/receipt.json"
printf '\nNative inbox staged: %s\n' "$target"
