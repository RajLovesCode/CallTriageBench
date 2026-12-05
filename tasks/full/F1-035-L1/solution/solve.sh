#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAicGFya2luZyIsICJhZGRyZXNzIjogIjI3IFMgQ3VtYmVybGFuZCBBdmVudWUiLCAiY2FsbGJhY2siOiAiNjA3NTU1MTIzNCJ9fQ==' | base64 -d > /app/response.json
