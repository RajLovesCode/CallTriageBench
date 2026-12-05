#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAiYWJhbmRvbmVkX3ZlaGljbGUiLCAiYWRkcmVzcyI6ICIyNyBOIEVsbWlyYSBSb2FkIiwgImNhbGxiYWNrIjogIjYwNzU1NTE3MDMifX0=' | base64 -d > /app/response.json
