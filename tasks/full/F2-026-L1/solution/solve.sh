#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiNjAzIENvcm5lbGwgU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTEzMjUifX0=' | base64 -d > /app/response.json
