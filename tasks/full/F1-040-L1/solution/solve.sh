#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAibm9pc2UiLCAiYWRkcmVzcyI6ICI1MDUwIFMgQnVmZmFsbyBTdHJlZXQiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTIzOSJ9fQ==' | base64 -d > /app/response.json
