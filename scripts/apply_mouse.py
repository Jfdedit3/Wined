# SPDX-License-Identifier: GPL-3.0-only
"""Restore and persist the relative mouse setting in Wined."""
from pathlib import Path

PATCHES = [
  [
    "java/com/winlator/cmod/container/Container.java",
    "private boolean isRelativeMouseMovement;",
    "private boolean isRelativeMouseMovement = true;"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "//      isRelativeMouseMovement = container.isRelativeMouseMovement();",
    "        // Older versions never restored this setting; default to relative input\n        // until the user explicitly changes it in Wined.\n        isRelativeMouseMovement = \"1\".equals(container.getExtra(\"winedRelativeMouse\", \"1\"));\n        container.setRelativeMouseMovement(isRelativeMouseMovement);"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        setupModernSidebar(renderer);\n    }",
    "        setupModernSidebar(renderer);\n        xServer.setRelativeMouseMovement(isRelativeMouseMovement);\n        updateRelativeMouseMenu();\n        ensurePointerCapture(\"initial-setup\");\n    }\n\n    private void updateRelativeMouseMenu() {\n        if (navigationView == null) return;\n        MenuItem mouse = navigationView.getMenu().findItem(R.id.main_menu_relative_mouse);\n        if (mouse != null) mouse.setChecked(isRelativeMouseMovement);\n    }\n\n    private void saveRelativeMousePreference() {\n        container.setRelativeMouseMovement(isRelativeMouseMovement);\n        container.putExtra(\"winedRelativeMouse\", isRelativeMouseMovement ? \"1\" : \"0\");\n        container.saveData();\n        updateRelativeMouseMenu();\n    }"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "                container.setRelativeMouseMovement(isRelativeMouseMovement);\n                xServer.setRelativeMouseMovement(isRelativeMouseMovement);",
    "                saveRelativeMousePreference();\n                xServer.setRelativeMouseMovement(isRelativeMouseMovement);"
  ]
]

def apply_mouse(main: Path):
    for relative, old, new in PATCHES:
        path = main / relative
        source = path.read_text(encoding="utf-8")
        expected = 2 if old.startswith("                container.setRelativeMouseMovement") else 1
        if source.count(old) != expected:
            raise RuntimeError(f"Mouse overlay: unexpected upstream anchor in {relative}: {old[:80]}")
        path.write_text(source.replace(old, new), encoding="utf-8")
    print("Wined relative mouse defaults and persistence applied.")
