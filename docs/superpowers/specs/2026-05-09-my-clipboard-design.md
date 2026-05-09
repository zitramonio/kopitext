# My Clipboard Design

Date: 2026-05-09
Status: approved for implementation planning

## Goal

Build a local Windows desktop app that lets the user copy frequently used text snippets in two or three clicks.

The app must run as an `.exe`, start without opening a terminal window, live in the Windows tray, and show a compact popup near the lower-right corner of the screen on left tray-icon click.

## Assumptions

- Target platform is Windows.
- The app is local-only and makes no network requests.
- The first version is a personal productivity tool, not a multi-user or cloud-synced app.
- Clipboard history is an explicit local feature visible in the app, not hidden monitoring.
- The project starts from an empty directory.

## Scope For Version 1

Included:

- Windows `.exe` build without console window.
- Tray icon.
- Compact popup UI.
- One-level folders.
- Text snippets in root and inside folders.
- Add, edit, and delete folders.
- Add, edit, and delete snippets.
- Copy snippet text to the system clipboard on click.
- Local clipboard history with the last 10 text values from the system clipboard.
- Clipboard history persists after app and Windows restart.
- Settings for autostart and clipboard history.

Excluded:

- Cloud sync.
- Import and export.
- Global hotkeys.
- Nested folders.
- Network features.
- Clipboard files, images, or rich content.
- Template variables.

## UX Design

The chosen popup layout is the "list with search and actions" variant.

Root popup contents:

- Search field.
- Add button.
- Settings button.
- User folders.
- System folder named `Буфер обмена`.
- Snippets that are not assigned to a folder.

Folder behavior:

- Folders have a required name.
- Folders are one level only.
- Clicking a folder opens its contents in the same popup.
- Folder view has a back control.
- Folder contents contain snippets only.

Snippet behavior:

- Snippets have required text.
- Snippets may have an optional title.
- If a title exists, the list displays the title.
- If a title does not exist, the list displays the beginning of the text in one line, clipped to the popup width.
- Clicking a snippet copies its full text to the system clipboard and hides the popup.

Editing behavior:

- The add button opens a small form with:
  - text;
  - optional title;
  - target folder or no folder.
- Each folder and snippet has an action menu with edit and delete.
- Deleting a folder that contains snippets requires confirmation and deletes contained snippets with the folder.

Clipboard history behavior:

- The `Буфер обмена` folder shows the last 10 text values observed in the system clipboard.
- History stores text only.
- Empty strings are ignored.
- Consecutive duplicates are ignored.
- History can be cleared.
- Clipboard history can be disabled in settings.
- Disabling clipboard history stops collecting new values. Existing history remains until the user clears it.

Tray behavior:

- The app starts minimized to tray.
- Left click on the tray icon toggles the popup near the lower-right screen corner.
- Losing focus hides the popup.
- Tray menu contains `Открыть`, `Настройки`, and `Выход`.

## Technical Design

Stack:

- Python.
- PySide6.
- PyInstaller.

Build:

- Use PyInstaller in windowed/no-console mode.
- The delivered app should start from an `.exe` without opening a terminal window.

Local storage:

- App data directory: `%APPDATA%\MyClipboard`.
- Main data file: `%APPDATA%\MyClipboard\data.json`.
- Settings file: `%APPDATA%\MyClipboard\settings.json`.

Autostart:

- Use the current-user Windows Run registry key:
  `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`.
- This avoids requiring administrator permissions.

Clipboard monitoring:

- Use PySide6 `QClipboard.dataChanged`.
- Store only plain text.
- Do not inspect files, images, or rich clipboard content.
- Do not send clipboard content anywhere.

Data shape:

```json
{
  "folders": [
    {
      "id": "folder-id",
      "name": "Клиенты"
    }
  ],
  "snippets": [
    {
      "id": "snippet-id",
      "folder_id": "folder-id-or-null",
      "title": "Необязательное название",
      "text": "Полный текст"
    }
  ],
  "clipboard_history": [
    "последний текст из системного буфера"
  ]
}
```

Settings shape:

```json
{
  "autostart_enabled": true,
  "clipboard_history_enabled": true
}
```

## Components

Expected modules:

- App bootstrap: creates `QApplication`, loads settings and data, initializes tray and clipboard watcher.
- Storage layer: reads and writes JSON files, validates default structures, handles atomic save if practical.
- Tray controller: owns tray icon, tray menu, and popup toggle.
- Popup window: renders root, folder view, clipboard history, search, and item actions.
- Edit dialogs: add/edit folder and add/edit snippet forms.
- Clipboard history service: listens to `QClipboard.dataChanged`, filters text, applies limit and duplicate rules, and persists data.
- Autostart service: reads and writes the Windows Run registry entry.

## Verification Plan

Automated tests:

- Storage creates default files when missing.
- Add/edit/delete folder.
- Add/edit/delete snippet.
- Delete folder with contained snippets after confirmation.
- Clipboard history keeps at most 10 items.
- Clipboard history ignores empty strings.
- Clipboard history ignores consecutive duplicates.

Manual checks:

- Run app from Python during development.
- Verify tray icon appears.
- Verify left click opens popup in the lower-right corner.
- Verify popup hides on focus loss.
- Verify clicking a snippet copies its full text.
- Verify add, edit, and delete flows.
- Verify clipboard history persists after app restart.
- Build `.exe` with PyInstaller.
- Verify `.exe` starts without terminal window.
- Verify autostart setting writes and removes the current-user Run registry value.

## Open Risks

- Windows security tools may treat clipboard access suspiciously if the feature looks hidden. The mitigation is explicit local-only behavior: tray icon, visible clipboard-history folder, settings toggle, text-only storage, no network access, and clear-history action.
- Tray and focus behavior may need small adjustments after manual Windows testing because desktop-window focus semantics can vary.
- PyInstaller packaging may require explicit inclusion of PySide6 platform plugins and icon assets.
