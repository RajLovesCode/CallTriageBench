#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjE0MyBTIFN0ZXdhcnQgQXZlbnVlIiwgImNhbGxiYWNrIjogIjYwNzU1NTEyMjgifX0=' | base64 -d > /app/response.json
