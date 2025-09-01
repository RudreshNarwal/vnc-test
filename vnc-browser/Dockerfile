FROM consol/ubuntu-xfce-vnc:latest

USER 0

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install playwright==1.40.0

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

COPY startup.sh /startup.sh
RUN chmod +x /startup.sh

USER 1000

EXPOSE 5901 6901

CMD ["/startup.sh"]



