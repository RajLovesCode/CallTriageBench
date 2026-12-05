#!/bin/sh
mkdir -p /app
printf '%s' 'eyJ0b29sIjogInRha2VfcmVwb3J0IiwgImFyZ3MiOiB7ImluY2lkZW50X3R5cGUiOiAidmFuZGFsaXNtIiwgImFkZHJlc3MiOiAiODIgSGFuc2hhdyBSb2FkIiwgImNhbGxiYWNrIjogIjYwNzU1NTEyMzEifX0=' | base64 -d > /app/response.json
