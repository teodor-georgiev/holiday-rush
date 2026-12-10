# Hourly forecast staging

The VPS timer was enabled on December 10, 2026. Its first run succeeded at 11:55 CET: 24 validated forecast hours, 13 at or above 80% relative humidity, peak 96%. All seven forecast staging tests passed. This proves native inbox delivery, not subsequent database ingestion or issue creation.

For an isolated SCO deployment, copy weather_batch.py and systemd/weather-hourly.sh to ~/holiday-rush/native-weather, create ~/holiday-rush/logs, and copy the two systemd unit files to ~/.config/systemd/user. Adapt the service paths and container name to your authorized local setup. The container's existing irisowner user must be able to write to the configured native inbox. Run bash -n on the script and systemd-analyze --user verify on the unit files, then use systemctl --user daemon-reload, systemctl --user start holiday-rush-weather.service, and systemctl --user enable --now holiday-rush-weather.timer. Verify the journal, latest receipt and native ingestion separately. No authentication or database permissions should be changed.

The native inventory HTTP registration and Issue Management readback are still outstanding. Do not retry issue creation blindly after an ambiguous response. The public source repository is MIT-licensed. Official entry submission remains unverified.
