#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjUwIEUgVGF1Z2hhbm5vY2sgQm91bGV2YXJkIiwgImNhbGxiYWNrIjogIjYwNzU1NTE5MTMifX0=' | base64 -d > /app/response.json
