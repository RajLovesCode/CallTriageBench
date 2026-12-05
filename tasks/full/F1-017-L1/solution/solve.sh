#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInJvdXRlX3RvIiwgImFyZ3MiOiB7ImRlcGFydG1lbnQiOiAicmVjb3JkcyJ9fQ==' | base64 -d > /app/response.json
