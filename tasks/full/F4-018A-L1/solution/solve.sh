#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAiYWJhbmRvbmVkX3ZlaGljbGUiLCAiYWRkcmVzcyI6ICI1MDUwIFcgVW5pdmVyc2l0eSBBdmVudWUiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTcxNyJ9fQ==' | base64 -d > /app/response.json
