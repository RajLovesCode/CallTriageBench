#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmVoaWNsZV9icmVha19pbiIsICJhZGRyZXNzIjogIjEwMyBTIEJ1ZmZhbG8gU3RyZWV0IiwgImNhbGxiYWNrIjogIjYwNzU1NTEzMzgifX0=' | base64 -d > /app/response.json
