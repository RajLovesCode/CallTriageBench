#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidGhlZnQiLCAiYWRkcmVzcyI6ICI1MDUwIFN0ZXdhcnQgQXZlbnVlIiwgImNhbGxiYWNrIjogIjYwNzU1NTEzMDAifX0=' | base64 -d > /app/response.json
