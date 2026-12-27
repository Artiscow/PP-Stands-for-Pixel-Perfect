# Editing the document

Editing needs Python 3.8 or newer, and nothing has to be installed.

```
python3 edit.py
```

This opens the document in the browser with saving switched on.

1. Press **✎ EDIT**, bottom right.
2. Click any text and type. Blocks can be moved, added and removed, and pictures can be pasted or dropped in.
3. **SAVE**, or Ctrl+S, writes into the document itself.
4. **DONE** goes back to the normal page.

Stop the helper with Ctrl+C in the terminal. The keys and tips are in the editor, under KEYS AND TIPS.

Every save first puts the version it replaces in `.backups/`, which keeps the newest 50 and stays out of git. Unsaved edits are also kept in the browser. If something else saved the file in the meantime, the editor asks before saving over it.

Opened with a double click, the page cannot write to the disk. The editor then asks for the page file, and SAVE downloads the edited copy.

After changing a picture or its name by hand, run `python3 edit.py --pack`. It refreshes the copies inside the page.

The EDIT button shows only on a page opened from this computer. The website does not have it.

Before editing, read `AGENTS.md` and then `STYLE.md`.
