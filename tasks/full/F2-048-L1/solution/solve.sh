#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAiYWJhbmRvbmVkX3ZlaGljbGUiLCAiYWRkcmVzcyI6ICI4MiBDYXNjYWRpbGxhIFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMzQ3In19' | base64 -d > /app/response.json
