#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiNTAgRSBDYXl1Z2EgU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTE3MjQifX0=' | base64 -d > /app/response.json
