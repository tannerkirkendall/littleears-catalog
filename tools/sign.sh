#!/bin/sh
# Signs catalog.json for the Little Ears app (ECDSA P-256, SHA-256, DER signature in catalog.json.sig).
# The private key never goes in this repo; by default it lives in ~/.littleears/. Back it up somewhere safe:
# losing it means shipping an app update with a new public key.
set -e
cd "$(dirname "$0")/.."
KEY="${LITTLEEARS_SIGNING_KEY:-$HOME/.littleears/catalog-signing-key.pem}"
python3 -I -c 'import json,sys; json.load(open("catalog.json"))' || { echo "catalog.json is not valid JSON"; exit 1; }
openssl dgst -sha256 -sign "$KEY" -out catalog.json.sig catalog.json
PUB="$(mktemp)"
openssl ec -in "$KEY" -pubout 2>/dev/null > "$PUB"
openssl dgst -sha256 -verify "$PUB" -signature catalog.json.sig catalog.json
rm -f "$PUB"
echo "Signed catalog.json (version $(python3 -I -c 'import json; print(json.load(open("catalog.json"))["version"])'))."
