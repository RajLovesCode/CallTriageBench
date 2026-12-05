#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInJvdXRlX3RvIiwgImFyZ3MiOiB7ImRlcGFydG1lbnQiOiAicm9hZHMifX0=' | base64 -d > /app/response.json
