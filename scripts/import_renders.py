"""Copy Storylight's web-size renders into images/ and record their sizes.

Render first with Storylight's frame_render, long_edges [1600, 560] and
quality 82, into an empty folder. That writes <name>-1600.jpg and
<name>-560.jpg for each frame, already developed and upright. This script
copies them byte for byte; it does not decode or resize.

Images for frames no longer in picks.txt are removed.

Usage:
  python scripts/import_renders.py <render-dir>
"""
import json
import os
import shutil
import sys

from PIL import Image  # reads each JPEG's size only

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
render_dir = sys.argv[1]
images = os.path.join(root, "images")
thumbs = os.path.join(images, "thumbs")

with open(os.path.join(root, "picks.txt")) as f:
    order = [f"_T1A{n}" for n in f.read().split()]

missing = [s for s in order for edge in (1600, 560)
           if not os.path.exists(os.path.join(render_dir, f"{s}-{edge}.jpg"))]
if missing:
    sys.exit(f"missing renders for {sorted(set(missing))}; nothing changed")

manifest = []
for stem in order:
    name = stem + ".jpg"
    shutil.copyfile(os.path.join(render_dir, f"{stem}-1600.jpg"), os.path.join(images, name))
    shutil.copyfile(os.path.join(render_dir, f"{stem}-560.jpg"), os.path.join(thumbs, name))
    with Image.open(os.path.join(images, name)) as full:
        w, h = full.size
    with Image.open(os.path.join(thumbs, name)) as small:
        tw, th = small.size
    manifest.append({"file": name, "w": w, "h": h, "tw": tw, "th": th})

keep = {m["file"] for m in manifest}
removed = 0
for folder in (images, thumbs):
    for name in os.listdir(folder):
        if name.startswith("_T1A") and name not in keep:
            os.remove(os.path.join(folder, name))
            removed += 1

with open(os.path.join(root, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=0)

print(f"{len(manifest)} frames imported; {removed} old image files removed")
