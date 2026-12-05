#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmVoaWNsZV9icmVha19pbiIsICJhZGRyZXNzIjogIjE0IFcgRHJ5ZGVuIFJvYWQiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTMyMCJ9fQ==' | base64 -d > /app/response.json
