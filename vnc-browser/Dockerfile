FROM consol/ubuntu-xfce-vnc:latest

USER 0

# Fix package repository issues and install dependencies
RUN apt-get clean && \
    rm -rf /var/lib/apt/lists/* && \
    apt-get update --fix-missing && \
    apt-get install -y --fix-missing --no-install-recommends \
    wget \
    gnupg \
    python3 \
    python3-pip \
    curl \
    # Add Chromium dependencies
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libgbm1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

# Install Chrome directly via wget (more reliable than apt repositories)
RUN wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
    && dpkg -i google-chrome-stable_current_amd64.deb || apt-get install -f -y \
    && rm google-chrome-stable_current_amd64.deb \
    && rm -rf /var/lib/apt/lists/*

# Skip Playwright installation - we only need Chrome for VNC display
# Chrome is already installed above and will be started by startup.sh

# Create startup script
COPY startup.sh /startup.sh
RUN chmod +x /startup.sh

# Set proper permissions for chrome user data directory
RUN mkdir -p /tmp/chrome-user-data && chmod 777 /tmp/chrome-user-data

USER 1000

EXPOSE 5901 6901 9222

ENTRYPOINT ["/startup.sh"]