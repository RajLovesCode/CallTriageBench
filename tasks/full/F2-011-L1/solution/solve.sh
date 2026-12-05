#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjI4NyBCdWZmYWxvIFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMzEwIn19' | base64 -d > /app/response.json
