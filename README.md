# Wined

Android ARM64 launcher for local Windows games, based on the GPL-3.0 WinXclipse engine (itself based on Winlator CMOD). Wined is a downstream project, not an official release of WinXclipse, Wine or Valve.

## Build
Download the APK from [GitHub Releases](https://github.com/Jfdedit3/Wined/releases). Each successful main-branch build publishes a versioned experimental pre-release with the ARM64 APK, corresponding source and SHA256 checksums. Pull requests and failed builds are never published. Artifacts remain available in GitHub Actions. Gradle dependencies and build outputs use the Gradle Actions cache; native C/C++ compilation uses ccache. Main-branch builds test and assemble the same release variant in one Gradle invocation. Only missing SDK packages are installed. The first optimized build populates the caches; subsequent runs can reuse them. Configuration caching is disabled during signing to avoid persisting signing configuration. The workflow checks out the pinned upstream source, retrieves Git LFS runtime assets and submodules, applies the Wined overlay, runs tests and builds the APK. The corresponding patched source is also uploaded. Main-branch releases require a persistent private signing key; the build fails if it is absent. The Android package remains com.jfdedit3.wined and the versionCode increases with each workflow run. Pull requests use debug signing and cannot publish releases.

## Signing setup (repository owner, once)
Run the following on a trusted computer with JDK and authenticated GitHub CLI. Keep the keystore backup offline. The public repository must never contain a private signing key.

```bash
bash scripts/setup-signing.sh
```

This creates a new local JKS (alias `wined`) and uploads two encrypted repository Actions secrets: `WINED_KEYSTORE_BASE64` and `WINED_KEYSTORE_PASSWORD`. If you already have the intended signing key, do not overwrite or regenerate it; upload that same key with the expected alias and password. After setup, rerun the latest failed workflow or dispatch a new build.

Earlier APKs were signed with ephemeral debug keys. Unless the exact original private key was retained, moving to the persistent key requires backing up your containers and uninstalling/reinstalling once. Subsequent signed builds with the same key can update in place. Never replace the persistent key without a migration plan.

Locally, with Git LFS, Python 3, JDK 17, Android SDK 34/35 and NDK 27.0.12077973:
```sh
bash scripts/prepare-engine.sh
cd engine
bash gradlew :app:testWinxclipseDebugUnitTest :app:assembleWinxclipseDebug
```

## Automatic audio
New containers default to Auto and the bundled `wt_210k_G.sf2` SoundFont. Auto first tries PulseAudio, checks for the AAudio sink before starting Wine, and falls back to ALSA-Reflector if the sink cannot be reached. Existing explicit driver choices and shortcut overrides are preserved; select Auto in both if needed. Auto uses the bundled MIDI font when none is selected. Manual drivers remain available. The startup probe checks sink availability, not end-to-end playback or individual game compatibility.

## Relative mouse input
Relative Mouse Movement is enabled by default for new and existing containers until explicitly changed. The in-game Input Controls dialog and quick menu save the choice per container, and subsequent launches restore it. Existing Android pointer-capture focus, keyboard and sidebar safeguards are retained. Disable it in Input Controls for games or desktop workflows that prefer absolute input.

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

## Wined tools and library (experimental)
The main library reuses the upstream shortcut discovery, cover grid and launch path, adding search, Big Picture access and per-game profiles. Wined Tools adds an opt-in foreground session service (Android can still stop the process; activity destruction ends the session), performance/thermal FPS presets, GPU information, gamepad input test, a user-confirmed GitHub APK updater with SHA256 and signing-certificate verification, and diagnostic ZIP export. Backup exports get unique timestamped folders. Component downloads require HTTPS; this does not authenticate unsigned third-party packages. Automatic graphics/runtime selection remains conservative: installed driver and Wine versions are preserved. Modular runtime delivery and deeper controller mapping, backup restore verification, and device-level regression testing remain planned.

CI also caches pinned LFS payloads and runs overlay regression smoke tests before the Android build. HTTPS is required for remote component downloads (loopback HTTP is allowed for local fixtures). These tests do not replace physical Android audio/input tests.

## Optional slim build and backup checksums
Dispatch Build Wined with `slim=true` to publish a second, smaller APK alongside the full offline APK. The slim variant externalizes the two large base archives (ImageFS and bundled ARM64EC Proton), with SHA256 and size embedded in its signed APK; it fetches them before a destructive base upgrade and caches verified archives by hash. All other components remain embedded. This variant needs internet on first installation/repair, and updates currently use the full APK. Normal pushes build only the full variant. Backups now include a SHA256 manifest checked before and after import (old backups remain supported; symlinks are not hashed). Controller tools expose upstream auto assignment and vibration preferences.

Both ordinary and resumable component transfers enforce HTTPS (with a loopback exception for local fixtures). Slim archives use the resumable transport and are authenticated by the hashes in the signed APK. Upstream third-party catalog entries without a checksum still cannot be cryptographically authenticated.
