#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAibm9pc2UiLCAiYWRkcmVzcyI6ICI4MiBXIEJ1ZmZhbG8gU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTEyMjcifX0=' | base64 -d > /app/response.json
