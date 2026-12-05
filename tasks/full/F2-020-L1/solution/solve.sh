#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiMjY1IEF1cm9yYSBBdmVudWUiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTMxOSJ9fQ==' | base64 -d > /app/response.json
