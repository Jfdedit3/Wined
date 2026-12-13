#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
assets=engine/app/src/main/assets
out=engine/app/build/outputs/apk/winxclipse/release
full="$(find "$out" -name '*.apk' -print -quit)"
test -n "$full"
cp "$full" "$RUNNER_TEMP/wined-full.apk"
mkdir -p dist
manifest="$assets/wined-runtime.properties"
restore() {
  for name in imagefs.tzst proton-9.0-arm64ec.tzst; do
    if [[ -f "dist/runtime-$name" && ! -f "$assets/$name" ]]; then cp "dist/runtime-$name" "$assets/$name"; fi
  done
  rm -f "$manifest"
}
trap restore EXIT
printf 'release=v0.1.0-preview.%s.%s\n' "$GITHUB_RUN_NUMBER" "$GITHUB_RUN_ATTEMPT" > "$manifest"
for name in imagefs.tzst proton-9.0-arm64ec.tzst; do
  printf '%s.sha256=%s\n%s.size=%s\n' "$name" "$(sha256sum "$assets/$name" | cut -d' ' -f1)" "$name" "$(stat -c%s "$assets/$name")" >> "$manifest"
  mv "$assets/$name" "dist/runtime-$name"
done
export WINED_VERSION_CODE=$((GITHUB_RUN_NUMBER + 1))
(cd engine && bash ../scripts/gradle-retry.sh --no-daemon --no-configuration-cache --build-cache --parallel --stacktrace :app:assembleWinxclipseRelease)
slim="$(find "$out" -name '*.apk' -print -quit)"
test -n "$slim"
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose --print-certs "$slim"
cp "$slim" dist/Wined-0.1.0-arm64-slim.apk
python3 - <<'PY'
import zipfile
with zipfile.ZipFile("dist/Wined-0.1.0-arm64-slim.apk") as apk:
    names=set(apk.namelist())
    assert "assets/wined-runtime.properties" in names
    assert "assets/imagefs.tzst" not in names
    assert "assets/proton-9.0-arm64ec.tzst" not in names
PY
