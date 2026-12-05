#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiMjIgTiBUYXVnaGFubm9jayBCb3VsZXZhcmQiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTUxMiJ9fQ==' | base64 -d > /app/response.json
