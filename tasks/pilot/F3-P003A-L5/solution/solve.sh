#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRyYW5zZmVyX2Rpc3BhdGNoZXIiLCAiYXJncyI6IHsicmVhc29uIjogImVtZXJnZW5jeSJ9fQ==' | base64 -d > /app/response.json
