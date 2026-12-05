#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmVoaWNsZV9icmVha19pbiIsICJhZGRyZXNzIjogIjgyIE4gQXVyb3JhIEF2ZW51ZSIsICJjYWxsYmFjayI6ICI2MDc1NTUxNTIyIn19' | base64 -d > /app/response.json
