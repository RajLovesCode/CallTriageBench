#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiNjc2IENhc2NhZGlsbGEgU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTEzNDkifX0=' | base64 -d > /app/response.json
