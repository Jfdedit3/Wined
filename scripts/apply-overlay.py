#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Apply Wined's identity and UI additions to the pinned upstream engine."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from apply_audio import apply_audio
from apply_mouse import apply_mouse
from apply_features import apply_features

root = Path(sys.argv[1]).resolve()
overlay = Path(__file__).resolve().parents[1] / "overlay"
app = root / "app"
main = app / "src/main"
gradle = app / "build.gradle"

def replace_exact(text, old, new, minimum=1):
    if text.count(old) < minimum:
        raise RuntimeError(f"Upstream layout changed: {old}")
    return text.replace(old, new)

s = gradle.read_text(encoding="utf-8")
s = replace_exact(s, 'applicationId "com.win.xclipse"', 'applicationId "com.jfdedit3.wined"', 2)
for flavor in ("antutu", "geekbench", "pubg"):
    s, n = re.subn(r"(?m)^        " + flavor + r" \{[^{}]*\}\n", "", s)
    if n != 1:
        raise RuntimeError(f"Expected exactly one {flavor} flavor")
s = replace_exact(s, 'versionName "0.9.6"', 'versionName "0.1.0"')
s = replace_exact(s, 'versionCode 27', 'versionCode = Integer.parseInt(System.getenv("WINED_VERSION_CODE") ?: "1")')
# Keep the inherited signing configuration for release builds only.
# Debug builds used by pull requests retain Android's standard debug key.
if s.count('signingConfig signingConfigs.winxclipseUpdate') != 2:
    raise RuntimeError("Unexpected upstream signing configuration")
s = s.replace('signingConfig signingConfigs.winxclipseUpdate', '', 1)
gradle.write_text(s, encoding="utf-8")
settings = root / "settings.gradle"
settings.write_text(replace_exact(settings.read_text(), 'rootProject.name = "Winlator"', 'rootProject.name = "Wined"'))
for p in (root / "local.properties", app / "local.properties"):
    p.unlink(missing_ok=True)

# Keep the Java/JNI namespace unchanged; only migrate hard-coded app IDs.
for base in (main / "java", main / "cpp", main / "res", main / "assets"):
    for p in base.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in {".java", ".kt", ".cpp", ".c", ".h", ".xml", ".json", ".sh", ".conf", ".ini", ".txt"}:
            continue
        if any(part in {"OpenXR-SDK", "sdl2"} for part in p.parts):
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if "com.win.xclipse" in t:
            p.write_text(t.replace("com.win.xclipse", "com.jfdedit3.wined"), encoding="utf-8")

for p in (main / "res").glob("values*/strings.xml"):
    t = p.read_text(encoding="utf-8")
    t = re.sub(r'(<string name="app_name(?:_winxclipse)?">)[^<]*(</string>)', r'\g<1>Wined\2', t)
    t = t.replace('<!ENTITY TERMUX_X11_APP_NAME "WinXclipse:X11">', '<!ENTITY TERMUX_X11_APP_NAME "Wined:X11">')
    p.write_text(t, encoding="utf-8")

manifest = main / "AndroidManifest.xml"
t = manifest.read_text(encoding="utf-8")
t = replace_exact(t, '@mipmap/ic_launcher_round', '@drawable/wined_icon')
t = replace_exact(t, '@mipmap/ic_launcher_alternative', '@drawable/wined_icon')
t = replace_exact(t, '@mipmap/ic_launcher', '@drawable/wined_icon')
manifest.write_text(t, encoding="utf-8")
locale = main / "res/xml/locales_config.xml"
locale.write_text(replace_exact(locale.read_text(), '</locale-config>', '    <locale android:name="fr" />\n</locale-config>'))
for relative in ("res/values-fr/strings.xml", "res/drawable/wined_icon.xml"):
    p = main / relative
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((overlay / relative).read_bytes())
    ET.parse(p)

apply_audio(main)
apply_mouse(main)
apply_features(main)

# Detect missing LFS payloads before spending time on the Android build.
for name in ("imagefs.tzst", "container_pattern_common.tzst", "proton-9.0-arm64ec_container_pattern.tzst", "proton-9.0-arm64ec.tzst"):
    p = main / "assets" / name
    if not p.is_file():
        raise RuntimeError(f"Missing runtime asset: {name}")
    with p.open("rb") as f:
        if f.read(4) != bytes.fromhex("28 b5 2f fd"):
            raise RuntimeError(f"Missing or invalid Zstandard runtime asset: {name}; check Git LFS")
print("Wined overlay and core runtime asset checks passed.")
