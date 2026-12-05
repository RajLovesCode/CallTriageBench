#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAibm9pc2UiLCAiYWRkcmVzcyI6ICI1MDUwIENvZGRpbmd0b24gUm9hZCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMzA5In19' | base64 -d > /app/response.json
