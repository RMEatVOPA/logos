"""
Builds logos.json from the files inside the logos/ folder.

Folder layout:
    logos/<Group>/<logo-folder>/<name>_<variant>.<ext>
    logos/<Group>/<logo-folder>/info.json   (optional)

Example:
    logos/VOPA/vopa-main/vopa_color.svg
    logos/VOPA/vopa-main/vopa_color.png
    logos/VOPA/vopa-main/vopa_white.png

The part after the LAST underscore is the variant (color, white, black,
horizontal, stacked ...). Files with the same variant are grouped, so one
variant can offer SVG + PNG + PDF downloads.

Folders whose name starts with "_" (like _example) are skipped.

Run locally from the repo root:   python scripts/build_manifest.py
(On GitHub this runs automatically whenever something in logos/ changes.)
"""

import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "logos"
OUT = ROOT / "logos.json"
PREVIEWS = ROOT / "previews"
THUMB_SIZE = 480          # longest side of the small card preview, in px
THUMB_QUALITY = 88        # WebP quality for the card preview

# Small previews are ONLY for showing logos on the cards, so the page loads fast.
# Downloads, copy links and the image-only view always use the ORIGINAL files.
try:
    from PIL import Image
except ImportError:          # Pillow missing: the page simply shows the originals
    Image = None


def make_thumb(src_rel, used):
    """Create previews/<hash>.webp for one original image; return its path or None."""
    if Image is None or not src_rel or src_rel.lower().endswith(".svg"):
        return None
    src = ROOT / src_rel
    digest = hashlib.sha1(src.read_bytes()).hexdigest()[:16]
    out = PREVIEWS / f"{digest}.webp"
    used.add(out.name)
    if not out.exists():
        PREVIEWS.mkdir(exist_ok=True)
        with Image.open(src) as im:
            im = im.convert("RGBA")
            im.thumbnail((THUMB_SIZE, THUMB_SIZE), Image.LANCZOS)
            im.save(out, "WEBP", quality=THUMB_QUALITY, method=6)
    return out.relative_to(ROOT).as_posix()

ALLOWED = {".svg", ".png", ".pdf", ".jpg", ".jpeg", ".webp", ".eps", ".ai"}
PREVIEW_ORDER = [".svg", ".png", ".webp", ".jpg", ".jpeg"]
VARIANT_ORDER = ["color", "colour", "primary", "horizontal", "stacked",
                 "icon", "black", "mono", "white", "reverse"]


def png_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            return w, h
    except OSError:
        pass
    return None


def pretty(text):
    names = {
        "bajaj finserv": "Bajaj Finserv",
        "nipun bharat": "NIPUN Bharat",
        "nm": "NM",
        "scertm": "SCERTM",
        "sym": "SYM",
        "tdd": "TDD",
        "vopa circle(small)": "VOPA Circle (Small)",
        "v school": "V-School",
        "vopa": "VOPA"
    }

    key = text.replace("-", " ").replace("_", " ").strip().lower()
    return names.get(key, text.title())

def variant_of(stem):
    return stem.rsplit("_", 1)[1].lower() if "_" in stem else "main"


def variant_rank(v):
    return VARIANT_ORDER.index(v) if v in VARIANT_ORDER else len(VARIANT_ORDER)


def build():
    logos = []
    used_thumbs = set()
    if not LOGOS.exists():
        LOGOS.mkdir()

    for group_dir in sorted(p for p in LOGOS.iterdir() if p.is_dir()):
        if group_dir.name.startswith("_"):
            continue
        for logo_dir in sorted(p for p in group_dir.iterdir() if p.is_dir()):
            if logo_dir.name.startswith("_"):
                continue

            info = {}
            info_file = logo_dir / "info.json"
            if info_file.exists():
                try:
                    info = json.loads(info_file.read_text(encoding="utf-8"))
                except json.JSONDecodeError as e:
                    print(f"WARNING: {info_file} is not valid JSON ({e}); ignoring it")

            variants = {}
            for f in sorted(logo_dir.iterdir()):
                if not f.is_file() or f.suffix.lower() not in ALLOWED:
                    continue
                v = variant_of(f.stem)
                entry = {
                    "format": f.suffix.lower().lstrip(".").replace("jpeg", "jpg").upper(),
                    "path": f.relative_to(ROOT).as_posix(),
                    "bytes": f.stat().st_size,
                }
                if f.suffix.lower() == ".png":
                    size = png_size(f)
                    if size:
                        entry["width"], entry["height"] = size
                variants.setdefault(v, []).append(entry)

            if not variants:
                continue

            variant_list = []
            for v in sorted(variants, key=lambda x: (variant_rank(x), x)):
                files = variants[v]
                preview = None
                for ext in PREVIEW_ORDER:
                    match = [x for x in files if x["path"].lower().endswith(ext)]
                    if match:
                        preview = match[0]["path"]
                        break
                files.sort(key=lambda x: ["SVG", "PDF", "EPS", "AI", "PNG", "WEBP", "JPG"].index(x["format"])
                           if x["format"] in ["SVG", "PDF", "EPS", "AI", "PNG", "WEBP", "JPG"] else 99)
                variant_list.append({
                    "variant": v,
                    "label": info.get("variant_labels", {}).get(v, pretty(v)),
                    "dark_background": v in ("white", "reverse") or v in info.get("dark_variants", []),
                    "preview": preview,
                    "thumb": make_thumb(preview, used_thumbs),
                    "files": files,
                })

            logos.append({
                "id": f"{group_dir.name}/{logo_dir.name}",
                "group": info.get("group", group_dir.name),
                "category": info.get("category", ""),
                "name": info.get("name", pretty(logo_dir.name)),
                "program": info.get("program", ""),
                "notes": info.get("notes", ""),
                "tags": info.get("tags", []),
                "order": info.get("order", 999),
                "variants": variant_list,
            })

    # remove previews of logos that were deleted or replaced
    if PREVIEWS.exists():
        for f in PREVIEWS.glob("*.webp"):
            if f.name not in used_thumbs:
                f.unlink()

    logos.sort(key=lambda x: (x["group"].lower(), x["order"], x["name"].lower()))
    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(logos),
        "logos": logos,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT.name}: {len(logos)} logo(s)")


if __name__ == "__main__":
    build()
