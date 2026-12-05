#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogImFza19jYWxsZXIiLCAiYXJncyI6IHsiZmllbGQiOiAiY2FsbGJhY2sifX0=' | base64 -d > /app/response.json
