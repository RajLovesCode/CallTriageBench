#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAibm9pc2UiLCAiYWRkcmVzcyI6ICI4MiBTIFVuaXZlcnNpdHkgQXZlbnVlIiwgImNhbGxiYWNrIjogIjYwNzU1NTE1MDAifX0=' | base64 -d > /app/response.json
