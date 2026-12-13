# Wined

Android ARM64 launcher for local Windows games, based on the GPL-3.0 WinXclipse engine (itself based on Winlator CMOD). Wined is a downstream project, not an official release of WinXclipse, Wine or Valve.

## Build
Download the APK from [GitHub Releases](https://github.com/Jfdedit3/Wined/releases). Each successful main-branch build publishes a versioned experimental pre-release with the ARM64 APK, corresponding source and SHA256 checksums. Pull requests and failed builds are never published. Artifacts remain available in GitHub Actions. The workflow checks out the pinned upstream source, retrieves Git LFS runtime assets and submodules, applies the Wined overlay, runs tests and builds the APK. The corresponding patched source is also uploaded. Debug APKs use a temporary debug signing key; do not rely on them for in-place upgrades between runs.

Locally, with Git LFS, Python 3, JDK 17, Android SDK 34/35 and NDK 27.0.12077973:
```sh
bash scripts/prepare-engine.sh
cd engine
bash gradlew :app:testWinxclipseDebugUnitTest :app:assembleWinxclipseDebug
```

## Engine and controls
- Wine and Android-adapted Proton (including ARM64EC), FEXCore and Box64.
- Per-container settings and shortcuts, DXVK, VKD3D-Proton, WineD3D where supported, Windows components, audio, CPU affinity, graphics settings, input controls, and logs.
- Component downloads use the upstream catalog and formats; do not install arbitrary desktop Proton builds into Android.
- Xclipse 920/940/950 support is inherited from upstream; Vulkan drivers and wrappers must match the device. Turnip is not a suitable default for Xclipse.
- Start at 960x540 or 1280x720, use the default supported wrapper and a compatibility CPU preset, and change one setting at a time.
- Wined uses its own package (com.jfdedit3.wined). It intentionally keeps the upstream Java/JNI namespace and target SDK 28 for the legacy executable runtime. It is intended for sideloading, not Google Play.

## Status
Initial source integration. Build and device compatibility must be verified; no game FPS or guaranteed compatibility is claimed. French translation is partial. The existing upstream store integrations and graphics behavior are inherited, not newly implemented.

## License and credits
The engine is pinned in `engine.lock`; see [WinXclipse](https://github.com/avavo/WinXclipse), its GPL-3.0 license, LICENSES and THIRD_PARTY_NOTICES.md. All upstream credits and licensing notices are retained. The Wined overlay is GPL-3.0-only. The workflow publishes the patched source alongside the APK for corresponding-source availability. Third-party runtime components retain their respective licenses.
