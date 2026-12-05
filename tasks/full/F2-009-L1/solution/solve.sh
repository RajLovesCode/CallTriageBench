#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmVoaWNsZV9icmVha19pbiIsICJhZGRyZXNzIjogIjE0IEUgU2VuZWNhIFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMzA4In19' | base64 -d > /app/response.json
