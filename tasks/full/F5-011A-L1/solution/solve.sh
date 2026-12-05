#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjIyIFMgQ29kZGluZ3RvbiBSb2FkIiwgImNhbGxiYWNrIjogIjYwNzU1NTE5MTAifX0=' | base64 -d > /app/response.json
