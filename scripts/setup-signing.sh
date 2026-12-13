#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
umask 077
repo=Jfdedit3/Wined
key="${HOME}/wined-release.jks"
command -v gh >/dev/null
command -v keytool >/dev/null
gh auth status
if [[ -e "$key" ]]; then
  echo "Refusing to overwrite existing key: $key" >&2
  exit 1
fi
read -r -s -p "New keystore password (at least 12 characters): " password
echo
read -r -s -p "Confirm password: " confirm
echo
[[ ${#password} -ge 12 && "$password" == "$confirm" ]] || { echo "Passwords do not match or are too short." >&2; exit 1; }
export WINED_SETUP_PASSWORD="$password"
trap 'unset WINED_SETUP_PASSWORD password confirm' EXIT
keytool -genkeypair -storetype JKS -keystore "$key" -alias wined -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Wined" -storepass:env WINED_SETUP_PASSWORD -keypass:env WINED_SETUP_PASSWORD
base64 < "$key" | tr -d '\r\n' | gh secret set WINED_KEYSTORE_BASE64 --repo "$repo"
printf '%s' "$password" | gh secret set WINED_KEYSTORE_PASSWORD --repo "$repo"
echo "Signing secrets uploaded. Back up $key securely; do not commit it."
