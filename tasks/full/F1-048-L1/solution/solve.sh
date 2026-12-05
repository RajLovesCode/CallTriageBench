#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAiYWJhbmRvbmVkX3ZlaGljbGUiLCAiYWRkcmVzcyI6ICIxNDMgTWVhZG93IFN0cmVldCIsICJjYWxsYmFjayI6ICI2MDc1NTUxMjQ3In19' | base64 -d > /app/response.json
