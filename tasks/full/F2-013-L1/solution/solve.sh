#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidGhlZnQiLCAiYWRkcmVzcyI6ICIxNTQwIFN0ZXdhcnQgQXZlbnVlIiwgImNhbGxiYWNrIjogIjYwNzU1NTEzMTIifX0=' | base64 -d > /app/response.json
