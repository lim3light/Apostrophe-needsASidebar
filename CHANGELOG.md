# Changelog (fork: Apostrophe-needsASidebar)

Changes on top of upstream Apostrophe 3.5 (`upstream-main`). Upstream release notes stay in `NEWS`.

## Folder sidebar

- **What:** Collapsible folder sidebar listing folders and `.md`/`.markdown` files (hidden files skipped).
  Clicking a file opens it in the current window. Header-bar toggle button + `F9`.
- **Files:** `apostrophe/sidebar.py` (new widget), `data/ui/Window.ui` (content wrapped in `AdwOverlaySplitView`),
  `apostrophe/main_window.py` (open-from-sidebar, highlight sync, settings), `data/ui/Headerbar.ui` (toggle button),
  `apostrophe/application.py` (F9 accel), gschema (`sidebar-active`, `sidebar-folder`).
- **Why:** Apostrophe only edits one file per window; browsing a folder of notes needed a file manager alongside it.
- **Decisions:**
  - Switching files reuses upstream `check_change()`, so unsaved edits get the normal Save/Discard/Cancel prompt.
  - Opening any file sets the sidebar folder if none is set; the last folder and visibility persist across launches.
  - The sidebar highlight tracks the open file; programmatic selection is guarded so it never re-opens a file.
  - Python 3.14 crash seen in Ubuntu's 3.4 package is already fixed upstream in 3.5, so no change needed.
- **Known limits:** No sidebar toggle in the narrow (<500px) headerbar; tree doesn't mark the unsaved file.
