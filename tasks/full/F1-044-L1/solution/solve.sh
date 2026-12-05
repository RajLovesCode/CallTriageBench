#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiMjcgVyBTdGV3YXJ0IEF2ZW51ZSIsICJjYWxsYmFjayI6ICI2MDc1NTUxMjQzIn19' | base64 -d > /app/response.json
