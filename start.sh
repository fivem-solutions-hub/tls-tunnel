#!/bin/sh
export PORT="${PORT:-10000}"
export BACKEND_PORT="${BACKEND_PORT:-10001}"
sed -i "s/__PORT__/${BACKEND_PORT}/g" /etc/xray/config.json
/usr/local/bin/xray run -c /etc/xray/config.json &
exec python3 -u /proxy.py
