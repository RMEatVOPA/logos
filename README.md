# VOPA Logo Library

A simple GitHub Pages site for sharing approved, high-quality logos.
The site reads `logos.json`, which is rebuilt **automatically** every time files in `logos/` change, so you never edit code to add a logo.

> ⚠️ This site is **public**. Upload only logos you are allowed to share (VOPA's own and program logos).
> Keep government and funder logos in SharePoint unless their guidelines allow public hosting.

---

## One-time setup

1. On GitHub (signed in as `rmeatvopa`), create a new **public** repository, e.g. `logos`.
2. Upload **everything** in this folder (including the hidden `.github` folder and `.nojekyll`).
   - Easiest way: open the repo in VS Code / GitHub Desktop and push, because the web uploader can skip hidden folders.
3. **Settings → Actions → General → Workflow permissions** → choose **Read and write permissions** → Save.
4. **Settings → Pages** → Source: *Deploy from a branch* → Branch: `main`, folder `/ (root)` → Save.
5. After a minute the site will be at `https://rmeatvopa.github.io/logos/`.

---

## Adding a logo

Folder layout:

```
logos/
  <Group>/                 ← becomes a filter button, e.g. VOPA, Programs
    <logo-folder>/         ← one folder per logo
      <name>_<version>.<ext>
      info.json            ← optional: display name, notes
```

Example:

```
logos/Programs/sym/
  sym_color.svg
  sym_color.png
  sym_white.svg
  sym_white.png
  info.json
```

**File naming rule:** the word after the **last underscore** is the version
(`color`, `white`, `black`, `horizontal`, `stacked`, `icon` …).
Files with the same version are grouped together, so `sym_color.svg` and `sym_color.png` appear as one card with two download buttons.
`white` and `reverse` versions are automatically previewed on a dark background.

**Supported formats:** SVG, PNG, PDF, JPG, WEBP, EPS, AI (EPS/AI/PDF can be downloaded but don't show a preview).

### info.json (optional)

```json
{
  "name": "संयम (SYM)",
  "program": "SYM",
  "notes": "Tagline: An Addiction Prevention Initiative. Use the white version on dark backgrounds.",
  "tags": ["sanyam", "addiction prevention"],
  "order": 1
}
```

- `name`: what the card shows (defaults to the folder name)
- `program`: small badge on the card
- `notes`: usage guidance shown under the downloads
- `tags`: extra words people can search for
- `order`: sort position within the group (lower = first)

If you leave out `info.json`, the folder name is used as the name.

### Uploading through the GitHub website

1. Open the repo → `logos` → your group folder → **Add file → Upload files**.
2. To make a new folder, use **Add file → Create new file** and type `Programs/sym/info.json` in the name box (the `/` creates the folders), paste the info and commit. Then upload the logo files into that folder.
3. Commit. Within about a minute the **Actions** tab shows "Update logo list" running, and the site updates shortly after.

### Hiding a logo without deleting it

Put an underscore at the start of its folder name (e.g. `_sym-old`) and it will be skipped.

---

## Quality checklist

- Always include an **SVG** (or PDF) master for each logo. It scales to any size without blurring.
- Export PNGs **at least 2000 px wide** with a **transparent background**.
- The site shows each PNG's pixel size on its download button, so low-resolution files are easy to spot.

## Removing the example

Delete the `logos/Example` folder once you've added your real logos.

## Running locally (optional)

```bash
python scripts/build_manifest.py   # rebuilds logos.json
python -m http.server              # then open http://localhost:8000
```
