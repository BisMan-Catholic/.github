#!/usr/bin/env python3
"""Copy screenshots exported from an .xcresult into fastlane's screenshots folders.

Usage: collect_screenshots.py ATTACHMENTS_DIR DEVICE OUT_DIR

ATTACHMENTS_DIR is the output of `xcrun xcresulttool export attachments`, whose
manifest.json maps each file to the attachment name given in the UI test
("01-Today", "iMessage-01-Bubbles", ...). Images are saved as JPEG (App Store
screenshots can't have an alpha channel) and named "<DEVICE>-<name>.jpg";
fastlane deliver works out the display size from the pixels.

- A name containing "iMessage" goes in an "iMessage" subfolder, which deliver
  uploads to the iMessage app section.
- A name starting "cpp-" is a custom product page shot: it goes to
  fastlane/custom-product-pages, out of deliver's reach (skipped for DEVICE
  "duo", since product pages use the iPhone and iPad sizes).
- With DEVICE "mac" (or a name starting "mac-"), each window capture is centered on a 2880x1800 background,
  since the Mac App Store only accepts a few exact sizes. The background is a
  vertical gradient between the two colors in MAC_BACKGROUND ("#rrggbb
  #rrggbb", default Marian blue). That needs Pillow (pip install pillow).
"""

import json
import os
import re
import subprocess
import sys

MAC_SIZE = (2880, 1800)
DEFAULT_BACKGROUND = "#2A4BA8 #0E1F55"


def colors(spec):
    parts = spec.split()
    if len(parts) != 2:
        parts = DEFAULT_BACKGROUND.split()
    return [tuple(int(p.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)) for p in parts]


def frame_mac(source, target, background):
    from PIL import Image

    top, bottom = colors(background)
    window = Image.open(source).convert("RGBA")
    canvas = Image.new("RGB", MAC_SIZE)
    for y in range(MAC_SIZE[1]):
        t = y / (MAC_SIZE[1] - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom, strict=True))
        canvas.paste(color, (0, y, MAC_SIZE[0], y + 1))
    max_w, max_h = MAC_SIZE[0] - 240, MAC_SIZE[1] - 200
    scale = min(max_w / window.width, max_h / window.height, 1.0)
    if scale < 1.0:
        size = (round(window.width * scale), round(window.height * scale))
        window = window.resize(size, Image.LANCZOS)
    x = (MAC_SIZE[0] - window.width) // 2
    y = (MAC_SIZE[1] - window.height) // 2
    canvas.paste(window, (x, y), window)
    canvas.save(target, "JPEG", quality=92)


def attachments(node):
    """Yield (exported file, human name) pairs from anywhere in the manifest."""
    if isinstance(node, dict):
        if "exportedFileName" in node:
            yield node["exportedFileName"], node.get("suggestedHumanReadableName", "")
        for value in node.values():
            yield from attachments(value)
    elif isinstance(node, list):
        for value in node:
            yield from attachments(value)


def to_jpeg(source, target):
    subprocess.run(
        [
            "sips",
            "-s",
            "format",
            "jpeg",
            "-s",
            "formatOptions",
            "92",
            source,
            "--out",
            target,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )


def main():
    if len(sys.argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    src, device, out = sys.argv[1:]
    background = os.environ.get("MAC_BACKGROUND", DEFAULT_BACKGROUND)
    manifest_path = os.path.join(src, "manifest.json")
    if not os.path.exists(manifest_path):
        print(f"No attachments for {device}")
        return 0
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    count = 0
    for exported, human in attachments(manifest):
        human = human or exported
        if not exported.lower().endswith((".png", ".jpg", ".jpeg", ".heic")):
            continue
        # "01-Today_0_1A2B....png" -> "01-Today"
        stem = os.path.splitext(human)[0]
        name = re.split(r"_\d+_", stem)[0] or os.path.splitext(exported)[0]
        if name.startswith("cpp-"):
            if device == "duo":
                continue
            fastlane = os.path.dirname(os.path.dirname(os.path.abspath(out)))
            folder = os.path.join(fastlane, "custom-product-pages")
        elif "imessage" in name.lower():
            folder = os.path.join(out, "iMessage")
        else:
            folder = out
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, f"{device}-{name}.jpg")
        source = os.path.join(src, exported)
        if device == "mac" or name.startswith("mac-"):
            frame_mac(source, target, background)
        else:
            to_jpeg(source, target)
        count += 1
        print(f"{os.path.relpath(target, out)}")
    print(f"{count} screenshot(s) for {device}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
