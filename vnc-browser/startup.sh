#!/bin/bash

# Start ChromeDriver on localhost and proxy to 0.0.0.0:9515 for remote access
echo "Starting ChromeDriver on port 9516..."
/usr/bin/chromedriver --port=9516 --whitelisted-ips= --verbose > /tmp/chromedriver.log 2>&1 &
echo "Starting socat proxy from 9515 to 9516..."
socat TCP-LISTEN:9515,fork,reuseaddr TCP:127.0.0.1:9516 &

# Give services a moment to start
sleep 2

# Start the VNC/desktop environment and keep container running
echo "Starting VNC environment..."
/dockerstartup/vnc_startup.sh --wait



