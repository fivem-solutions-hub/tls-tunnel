#!/bin/sh
sed -i "s/__PORT__/${PORT:-10000}/g" /etc/xray/config.json
exec /usr/local/bin/xray run -c /etc/xray/config.json
