#!/bin/bash

# Start the VNC/desktop environment first
echo "Starting VNC environment..."
/dockerstartup/vnc_startup.sh --wait &

# Wait for display to be ready
sleep 5

# Start Chromium browser with remote debugging enabled for Playwright
echo "Starting Chromium with remote debugging..."
DISPLAY=:1 chromium-browser \
    --remote-debugging-port=9222 \
    --remote-debugging-address=0.0.0.0 \
    --no-sandbox \
    --disable-dev-shm-usage \
    --disable-gpu \
    --disable-extensions \
    --disable-plugins \
    --disable-default-apps \
    --disable-sync \
    --user-data-dir=/tmp/chrome-user-data \
    --window-size=1920,1080 \
    > /tmp/chromium.log 2>&1 &

# Keep container running
wait



