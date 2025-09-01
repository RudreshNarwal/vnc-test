FROM consol/ubuntu-xfce-vnc:latest

USER 0

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    chromium-browser \
    chromium-chromedriver \
    socat \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install selenium==4.23.0

COPY startup.sh /startup.sh
RUN chmod +x /startup.sh

USER 1000

EXPOSE 5901 6901

CMD ["/startup.sh"]



