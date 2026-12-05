#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRyYW5zZmVyX2Rpc3BhdGNoZXIiLCAiYXJncyI6IHsicmVhc29uIjogImNhbGxlcl9yZXF1ZXN0In19' | base64 -d > /app/response.json
