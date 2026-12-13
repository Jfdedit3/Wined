# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import shutil

PATCHES = [
  [
    "AndroidManifest.xml",
    "<uses-permission android:name=\"android.permission.FOREGROUND_SERVICE\" />",
    "<uses-permission android:name=\"android.permission.FOREGROUND_SERVICE\" />\n    <uses-permission android:name=\"android.permission.REQUEST_INSTALL_PACKAGES\" />"
  ],
  [
    "AndroidManifest.xml",
    "    </application>",
    "        <activity android:name=\"com.winlator.cmod.wined.WinedToolsActivity\" android:exported=\"false\" />\n        <service android:name=\"com.winlator.cmod.wined.SessionService\" android:exported=\"false\" />\n    </application>"
  ],
  [
    "res/menu/main_menu.xml",
    "android:title=\"@string/shortcuts\"",
    "android:title=\"@string/wined_library\""
  ],
  [
    "res/menu/main_menu.xml",
    "        <item android:icon=\"@drawable/icon_settings\" android:id=\"@+id/main_menu_settings\"",
    "        <item android:icon=\"@drawable/icon_settings\" android:id=\"@+id/wined_tools\" android:title=\"@string/wined_tools\" />\n        <item android:icon=\"@drawable/icon_settings\" android:id=\"@+id/main_menu_settings\""
  ],
  [
    "java/com/winlator/cmod/MainActivity.java",
    "            case R.id.main_menu_settings:",
    "            case R.id.wined_tools:\n                startActivity(new Intent(this, com.winlator.cmod.wined.WinedToolsActivity.class));\n                drawerLayout.closeDrawers();\n                break;\n            case R.id.main_menu_settings:"
  ],
  [
    "java/com/winlator/cmod/ShortcutsFragment.java",
    "MainActivity.setTabTitle(requireActivity(), R.string.shortcuts);",
    "MainActivity.setTabTitle(requireActivity(), R.string.wined_library);"
  ],
  [
    "java/com/winlator/cmod/ShortcutsFragment.java",
    "        return frameLayout;\n    }",
    "        android.widget.LinearLayout library = new android.widget.LinearLayout(requireContext());\n        library.setOrientation(android.widget.LinearLayout.VERTICAL);\n        android.widget.EditText search = new android.widget.EditText(requireContext());\n        search.setSingleLine(true); search.setHint(\"Rechercher un jeu\");\n        library.addView(search);\n        search.addTextChangedListener(new android.text.TextWatcher() {\n            public void beforeTextChanged(CharSequence s,int start,int count,int after) {}\n            public void onTextChanged(CharSequence s,int start,int before,int count) {\n                winedSearch = s.toString(); filterWinedLibrary();\n            }\n            public void afterTextChanged(android.text.Editable s) {}\n        });\n        android.widget.Button bigPicture = new android.widget.Button(requireContext());\n        bigPicture.setText(\"Big Picture\");\n        bigPicture.setOnClickListener(v -> startActivity(new Intent(requireContext(), BigPictureActivity.class)));\n        library.addView(bigPicture);\n        library.addView(frameLayout,new android.widget.LinearLayout.LayoutParams(-1,0,1));\n        return library;\n    }\n\n    private String winedSearch = \"\";\n    private ArrayList<Shortcut> winedAllGames = new ArrayList<>();\n    private void filterWinedLibrary() {\n        if (recyclerView == null || emptyTextView == null) return;\n        ArrayList<Shortcut> filtered = new ArrayList<>();\n        String query = winedSearch.toLowerCase(java.util.Locale.ROOT).trim();\n        for (Shortcut s : winedAllGames)\n            if (s.name.toLowerCase(java.util.Locale.ROOT).contains(query)\n                    || s.container.getName().toLowerCase(java.util.Locale.ROOT).contains(query)) filtered.add(s);\n        recyclerView.setAdapter(new ShortcutsAdapter(filtered));\n        emptyTextView.setVisibility(filtered.isEmpty() && wineDiscoveryFinished ? View.VISIBLE : View.GONE);\n    }"
  ],
  [
    "java/com/winlator/cmod/ShortcutsFragment.java",
    "                    recyclerView.setAdapter(new ShortcutsAdapter(loadedShortcuts));\n                    emptyTextView.setVisibility(loadedShortcuts.isEmpty()\n                            && wineDiscoveryFinished ? View.VISIBLE : View.GONE);",
    "                    winedAllGames = loadedShortcuts;\n                    filterWinedLibrary();"
  ],
  [
    "java/com/winlator/cmod/ShortcutsFragment.java",
    "            listItemMenu.inflate(R.menu.shortcut_popup_menu);",
    "            listItemMenu.inflate(R.menu.shortcut_popup_menu);\n            listItemMenu.getMenu().add(0, R.id.wined_game_profile, 0, \"Profil Wined\");"
  ],
  [
    "java/com/winlator/cmod/ShortcutsFragment.java",
    "                if (itemId == R.id.shortcut_settings) {",
    "                if (itemId == R.id.wined_game_profile) {\n                    String[] ids = {\"\", \"manual\", \"balanced\", \"performance\", \"economy\"};\n                    String[] labels = {\"Profil global\", \"Manuel\", \"Équilibré\", \"Performance\", \"Économie\"};\n                    new android.app.AlertDialog.Builder(context).setTitle(\"Profil de \" + shortcut.name)\n                        .setSingleChoiceItems(labels, Math.max(0, java.util.Arrays.asList(ids).indexOf(shortcut.getExtra(\"winedProfile\"))), (d,which) -> {\n                            shortcut.putExtra(\"winedProfile\", which==0?null:ids[which]);\n                            shortcut.saveData(); d.dismiss();\n                        }).setNegativeButton(android.R.string.cancel,null).show();\n                    return true;\n                }\n                if (itemId == R.id.shortcut_settings) {"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "    private boolean isPaused = false;",
    "    private boolean isPaused = false;\n    private boolean winedBackground;\n    private String winedProfile = \"manual\";\n    private int winedOriginalFps;\n    private final Runnable winedThermal = new Runnable() {\n        public void run() {\n            if (!pointerActivityResumed || sessionStopped.get() || !com.winlator.cmod.wined.WinedPolicy.validProfile(winedProfile) || xServerView == null) return;\n            int thermal = 0;\n            if (android.os.Build.VERSION.SDK_INT >= 29) thermal = getSystemService(android.os.PowerManager.class).getCurrentThermalStatus();\n            int cap = com.winlator.cmod.wined.WinedPolicy.fps(winedProfile, thermal);\n            int next = com.winlator.cmod.wined.WinedPolicy.effectiveFps(getStoredFpsLimit(), cap);\n            if (xServerView.getRenderer().getFpsLimit() != next) {\n                setFpsLimit(xServerView.getRenderer(), next, false);\n                updateSidebarFpsLabel(next);\n            }\n            sidebarHandler.postDelayed(this, 10000);\n        }\n    };"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        // vkBasalt via Video tab (Container + Shortcut) - moved from shortcut-only",
    "        winedProfile = shortcut != null ? shortcut.getExtra(\"winedProfile\", preferences.getString(\"winedProfile\", \"manual\")) : preferences.getString(\"winedProfile\", \"manual\");\n        if (com.winlator.cmod.wined.WinedPolicy.validProfile(winedProfile)) {\n            android.app.ActivityManager.MemoryInfo memory = new android.app.ActivityManager.MemoryInfo();\n            getSystemService(android.app.ActivityManager.class).getMemoryInfo(memory);\n            screenSize = com.winlator.cmod.wined.WinedPolicy.resolution(winedProfile, memory.totalMem / 1048576L);\n        }\n        // vkBasalt via Video tab (Container + Shortcut) - moved from shortcut-only"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        if (launchBlockedByContentOperation) return;\n        if (refreshDisplayManager == null)",
    "        if (launchBlockedByContentOperation) return;\n        winedBackground = preferences.getBoolean(\"winedBackground\", false);\n        if (winedBackground && !sessionStopped.get()) {\n            try {\n                Intent service = new Intent(this, com.winlator.cmod.wined.SessionService.class);\n                service.putExtra(\"resume\", new Intent(getIntent()));\n                startForegroundService(service);\n            } catch (RuntimeException e) { winedBackground = false; Log.w(\"Wined\", \"Background service unavailable\", e); }\n        }\n        sidebarHandler.removeCallbacks(winedThermal);\n        sidebarHandler.postDelayed(winedThermal, 1000);\n        if (refreshDisplayManager == null)"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "                environment.onPause();",
    "                if (!winedBackground) environment.onPause();"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        handler.removeCallbacks(savePlaytimeRunnable);\n        ProcessHelper.pauseAllWineProcesses();",
    "        handler.removeCallbacks(savePlaytimeRunnable);\n        sidebarHandler.removeCallbacks(winedThermal);\n        if (!winedBackground || isPaused) ProcessHelper.pauseAllWineProcesses();"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "    protected void onDestroy() {\n        while (!sidebarDialogs",
    "    protected void onDestroy() {\n        stopService(new Intent(this, com.winlator.cmod.wined.SessionService.class));\n        sidebarHandler.removeCallbacks(winedThermal);\n        while (!sidebarDialogs"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        if (!sessionStopped.compareAndSet(false, true)) return;",
    "        if (!sessionStopped.compareAndSet(false, true)) return;\n        stopService(new Intent(this, com.winlator.cmod.wined.SessionService.class));\n        sidebarHandler.removeCallbacks(winedThermal);"
  ],
  [
    "java/com/winlator/cmod/container/ContainerManager.java",
    "File exportDir=new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),\"Winlator/Backups/Containers\");",
    "File exportDir=new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),\"Winlator/Backups/Containers/\"+new java.text.SimpleDateFormat(\"yyyyMMdd-HHmmss-SSS\",java.util.Locale.ROOT).format(new java.util.Date()));"
  ],
  [
    "java/com/winlator/cmod/contents/Downloader.java",
    "            URL url = new URL(address);",
    "            URL url = new URL(address);\n            if (!\"https\".equalsIgnoreCase(url.getProtocol())) return false;"
  ]
]

PATCHES.extend([
  [
    "java/com/winlator/cmod/core/TarCompressorUtils.java",
    "InputStream input = context.getAssets().open(assetFile);",
    "InputStream input = com.winlator.cmod.wined.RuntimeAssets.open(context, assetFile);"
  ],
  [
    "java/com/winlator/cmod/xenvironment/ImageFsInstaller.java",
    "                final int[] wineCompleted = {0};",
    "                boolean imageNeeded = forceImage || !imageFs.isValid() || imageFs.getVersion() < LATEST_VERSION;\n                boolean wineNeeded = imageNeeded;\n                for (String version : wineVersions)\n                    wineNeeded |= !ImageFsMaintenance.hasBundledWine(new File(root, \"opt/\" + version));\n                com.winlator.cmod.wined.RuntimeAssets.prefetchIfNeeded(context, imageNeeded, wineNeeded);\n                final int[] wineCompleted = {0};"
  ],
  [
    "java/com/winlator/cmod/container/ContainerManager.java",
    "                // Get the next container ID and set the new container name",
    "                com.winlator.cmod.wined.BackupIntegrity.verifyIfPresent(importDir);\n                // Get the next container ID and set the new container name"
  ],
  [
    "java/com/winlator/cmod/container/ContainerManager.java",
    "                // Create the new container object and load the configuration copied with it",
    "                try { com.winlator.cmod.wined.BackupIntegrity.verifyIfPresent(newContainerDir); }\n                catch (java.io.IOException error) { FileUtils.delete(newContainerDir); throw error; }\n                com.winlator.cmod.wined.BackupIntegrity.removeManifest(newContainerDir);\n                // Create the new container object and load the configuration copied with it"
  ],
  [
    "java/com/winlator/cmod/container/ContainerManager.java",
    "                completed=destination;",
    "                com.winlator.cmod.wined.BackupIntegrity.write(destination);\n                completed=destination;"
  ]
])

PATCHES.extend([
  [
    "java/com/winlator/cmod/contents/ResumableDownload.java",
    "        if (control == null) throw new IllegalArgumentException(\"A download control is required\");",
    "        if (control == null) throw new IllegalArgumentException(\"A download control is required\");\n        try { if (!Downloader.isTrustedTransport(new URL(address))) return Result.FAILED; }\n        catch (java.net.MalformedURLException e) { return Result.FAILED; }"
  ],
  [
    "java/com/winlator/cmod/contents/ResumableDownload.java",
    "                        int response = connection.getResponseCode();",
    "                        int response = connection.getResponseCode();\n                        if (!Downloader.isTrustedTransport(connection.getURL())) return Result.FAILED;"
  ]
])

def apply_features(main: Path):
    for relative, old, new in PATCHES:
        path = main / relative
        source = path.read_text(encoding="utf-8")
        expected = 2 if relative.endswith("Downloader.java") else 1
        if source.count(old) != expected:
            raise RuntimeError(f"Feature overlay: unexpected anchor {relative}: {old[:80]}")
        path.write_text(source.replace(old, new, 1), encoding="utf-8")
    downloader = main / "java/com/winlator/cmod/contents/Downloader.java"
    source = downloader.read_text(encoding="utf-8")
    source = source.replace("URL url = new URL(address);\n            connection = url.openConnection();", "URL url = new URL(address);\n            if (!\"https\".equalsIgnoreCase(url.getProtocol())) return null;\n            connection = url.openConnection();")
    source = source.replace("int response = connection.getResponseCode();", "int response = connection.getResponseCode();\n            if (!\"https\".equalsIgnoreCase(connection.getURL().getProtocol())) return false;")
    source = source.replace("int response = ((HttpURLConnection) connection).getResponseCode();", "int response = ((HttpURLConnection) connection).getResponseCode();\n                if (!\"https\".equalsIgnoreCase(connection.getURL().getProtocol())) return null;")
    source = source.replace('!"https".equalsIgnoreCase(url.getProtocol())', '!isTrustedTransport(url)')
    source = source.replace('!"https".equalsIgnoreCase(connection.getURL().getProtocol())', '!isTrustedTransport(connection.getURL())')
    source = source.replace('public class Downloader {', '''public class Downloader {
    // Loopback HTTP is supported for local fixtures and local content servers only.
    static boolean isTrustedTransport(URL url) {
        return "https".equalsIgnoreCase(url.getProtocol())
            || ("http".equalsIgnoreCase(url.getProtocol())
                && ("127.0.0.1".equals(url.getHost()) || "[::1]".equals(url.getHost())));
    }
''')
    downloader.write_text(source, encoding="utf-8")
    root = Path(__file__).resolve().parents[1] / "overlay"
    for relative in ("java/com/winlator/cmod/wined", "res/values/wined_features.xml"):
        src = root / relative
        dst = main / relative
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    tests = main.parent / "test/java/com/winlator/cmod/wined"
    tests.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / "test/WinedPolicyTest.java", tests / "WinedPolicyTest.java")
    print("Wined feature overlay applied.")
