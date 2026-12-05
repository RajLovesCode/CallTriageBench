#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInJvdXRlX3RvIiwgImFyZ3MiOiB7ImRlcGFydG1lbnQiOiAiYW5pbWFsX2NvbnRyb2wifX0=' | base64 -d > /app/response.json
