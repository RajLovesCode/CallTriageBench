#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogImFza19jYWxsZXIiLCAiYXJncyI6IHsiZmllbGQiOiAiYWRkcmVzcyJ9fQ==' | base64 -d > /app/response.json
