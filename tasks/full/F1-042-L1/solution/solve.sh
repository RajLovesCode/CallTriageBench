#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAiYWJhbmRvbmVkX3ZlaGljbGUiLCAiYWRkcmVzcyI6ICIzNiBXIE1lYWRvdyBTdHJlZXQiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTI0MSJ9fQ==' | base64 -d > /app/response.json
