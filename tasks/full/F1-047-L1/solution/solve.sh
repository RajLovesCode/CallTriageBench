#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjIyIEUgQ2F5dWdhIFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMjQ2In19' | base64 -d > /app/response.json
