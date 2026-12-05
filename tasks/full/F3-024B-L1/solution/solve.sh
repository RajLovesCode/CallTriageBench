#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiNDE4IFcgU3Rld2FydCBBdmVudWUiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTUyMyJ9fQ==' | base64 -d > /app/response.json
