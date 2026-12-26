FROM alpine:3.20
RUN apk add --no-cache curl unzip python3 py3-cryptography && \
    curl -fL -o /tmp/xray.zip https://github.com/XTLS/Xray-core/releases/latest/download/Xray-linux-64.zip && \
    unzip /tmp/xray.zip -d /usr/local/bin && chmod +x /usr/local/bin/xray && rm /tmp/xray.zip
COPY config.json /etc/xray/config.json
COPY gencert.py /gencert.py
COPY proxy.py /proxy.py
COPY tcp_shim.py /tcp_shim.py
COPY start.sh /start.sh
RUN chmod +x /start.sh
CMD ["/start.sh"]
