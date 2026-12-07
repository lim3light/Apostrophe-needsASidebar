# Changelog (fork: Apostrophe-needsASidebar)

Changes on top of upstream Apostrophe 3.5 (`upstream-main`). Upstream release notes stay in `NEWS`.

## Preview: links, raw HTML, mermaid diagrams

- **Links** (`apostrophe/preview_web_view.py`, `apostrophe/preview_handler.py`):
  `#anchor` links scroll the preview (previously sent `file://localhost/#x` to the browser);
  links to `.md`/`.markdown` files open in Apostrophe via the sidebar's open path (save prompt included);
  web links and other files open via `Gtk.UriLauncher` (default browser/app) instead of Python's `webbrowser`.
- **Raw HTML:** preview page base URI is now the file's folder (was `file://localhost/`), so relative links in raw
  HTML resolve. The upstream "Preview Security" preference (Ask / Restricted / Unrestricted) was implemented but
  hidden; it is now visible in `data/ui/Preferences.ui`. Default stays "Ask".
- **Mermaid** (`data/media/js/mermaid.min.js` 12.4.1 MIT + `mermaid.LICENSE`, `mermaid_loader.js`, `scroll.js`):
  ```` ```mermaid ```` blocks render as diagrams. Bundled for offline use (5.7 MB); only loaded when a page has a
  diagram. Theme follows the preview background. `scroll.js` posts "rendered" after diagrams draw so scroll sync
  uses the final height.
- **Bug fix (upstream race):** HTML produced while the preview was still loading was re-queued then cleared on
  `LoadEvent.FINISHED`, leaving the preview stale (visible after switching files). Pending HTML is now loaded in
  `on_rendered`, after `loading` is cleared.
- **Known limits:** HTML/PDF export doesn't render mermaid (pandoc export path is separate).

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
