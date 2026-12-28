# Viewers

The ways to open an `.excalidraw` file, the best first. Check for a local one before you use the website: a local viewer opens the file itself, so the changes of the user go back into it, and nothing leaves the machine.

Pick in this order:

1. The viewer that the user names.
2. `<visualize-concept.viewer>`, a setting in `~/.ezskills/config/init.md`: `editor`, `obsidian`, or the address of a running Excalidraw. It has no default.
3. The first one below whose "applies when" line holds.

To check before there is a drawing, run `python3 -I <skill dir>/scripts/draw.py --find [folder]`. It checks the first two. Say in the reply which viewer you used.

## 1. A code editor with the Excalidraw extension

- **Applies when:** the script prints a "Local" line for VS Code, VS Code Insiders, or Cursor. It looks for the command of the editor and the extension `pomdtr.excalidraw-editor`.
- **Open:** `draw.py <description.json> --open`, or `code <file.excalidraw>`.
- **Limits:** needs a screen on this machine. The script does not see an extension in another profile or on a remote host.

## 2. Obsidian with the Excalidraw plugin

- **Applies when:** the drawing is inside a vault that has the folder `.obsidian/plugins/obsidian-excalidraw-plugin`. The script prints a "Local" line for it.
- **Open:** write the drawing into the vault, and tell the user its path there. The `vault` setting of the init file is the notes vault of the user, so ask before you write in it.
- **Limits:** the plugin keeps its own drawings as `.excalidraw.md`. It can open a plain `.excalidraw` file, and can offer to convert it.

## 3. Excalidraw that runs on this machine

- **Applies when:** the address from the setting or from the user answers, or `http://localhost:3000` answers with a page that has "Excalidraw" in its title. Do not search the disk for a copy, and do not start one without a request.
- **Open:** give the user the address and the path of the file. In the page: menu, Open, then the file.
- **Limits:** the page works on its own copy, so the user must save the file to keep a change.

## 4. The website (the fallback)

- **Applies when:** always.
- **Open:** https://excalidraw.com, menu, Open, then the file.
- **Limits:** it is not local. Say so before the user opens a drawing with private names or data there. The page works on its own copy, as in 3.

## An image to look at

The `.svg` preview opens in each browser. It has the same content and places as the drawing, with simpler lines, and nobody can edit it as a drawing.

For a PNG, use a browser on this machine with no window, and a size that fits the `viewBox` at the top of the SVG:

```sh
google-chrome --headless --screenshot=<file.png> --window-size=<width>,<height> file://<absolute path of the .svg>
```

`chromium` takes the same options.
