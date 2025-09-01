#!/bin/bash

# Start the VNC/desktop environment
echo "Starting VNC environment..."
/dockerstartup/vnc_startup.sh --wait &
VNC_PID=$!

# Wait for VNC to be ready
echo "Waiting for VNC to start..."
for i in {1..30}; do
    if [ -f /tmp/.X1-lock ]; then
        echo "VNC started successfully"
        break
    fi
    sleep 1
done

# Start Chrome with remote debugging
echo "Starting Chrome with remote debugging..."
export DISPLAY=:1

# Use google-chrome instead of google-chrome-stable
google-chrome \
    --remote-debugging-port=9222 \
    --remote-debugging-address=0.0.0.0 \
    --no-sandbox \
    --disable-dev-shm-usage \
    --disable-gpu \
    --disable-web-security \
    --disable-features=IsolateOrigins,site-per-process \
    --disable-blink-features=AutomationControlled \
    --user-data-dir=/tmp/chrome-user-data \
    --window-size=1920,1080 \
    --start-maximized \
    about:blank \
    > /tmp/chrome.log 2>&1 &

CHROME_PID=$!

# Monitor processes
echo "Chrome PID: $CHROME_PID"
echo "VNC PID: $VNC_PID"

# Wait for Chrome to start
sleep 3

# Keep container running and monitor processes
while true; do
    if ! kill -0 $VNC_PID 2>/dev/null; then
        echo "VNC process died, exiting..."
        exit 1
    fi
    if ! kill -0 $CHROME_PID 2>/dev/null; then
        echo "Chrome process died, restarting..."
        google-chrome \
            --remote-debugging-port=9222 \
            --remote-debugging-address=0.0.0.0 \
            --no-sandbox \
            --disable-dev-shm-usage \
            --disable-gpu \
            --user-data-dir=/tmp/chrome-user-data \
            --window-size=1920,1080 \
            about:blank \
            > /tmp/chrome.log 2>&1 &
        CHROME_PID=$!
    fi
    sleep 5
done