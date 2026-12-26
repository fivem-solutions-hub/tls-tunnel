#!/bin/sh
export PORT="${PORT:-10000}"
export BACKEND_PORT="${BACKEND_PORT:-10001}"
export TCP_LISTEN_PORT="${TCP_LISTEN_PORT:-8443}"
export TCP_BACKEND_PORT="${TCP_BACKEND_PORT:-8444}"
mkdir -p /etc/xray
python3 /gencert.py /etc/xray/fullchain.pem /etc/xray/privkey.pem
sed -i "s/__PORT__/${BACKEND_PORT}/g" /etc/xray/config.json
/usr/local/bin/xray run -c /etc/xray/config.json &
python3 -u /tcp_shim.py &
exec python3 -u /proxy.py
