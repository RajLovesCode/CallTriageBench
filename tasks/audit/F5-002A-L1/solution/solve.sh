#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjUwNTAgUyBNZWFkb3cgU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTE5MDEifX0=' | base64 -d > /app/response.json
