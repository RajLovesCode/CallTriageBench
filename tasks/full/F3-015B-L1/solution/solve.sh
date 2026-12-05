#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiNTA1MCBCdWZmYWxvIFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxNTE0In19' | base64 -d > /app/response.json
