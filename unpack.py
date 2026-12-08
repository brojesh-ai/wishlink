"""Restore a wishlink site folder from a self-contained wishlink HTML file (built with --inline).

  python unpack.py wishlink.html SITE_DIR

The self-contained file carries the whole list and every image, so it doubles as the backup:
this writes SITE_DIR/data.json and SITE_DIR/img/*.webp back out of it. Run new_site.py on
SITE_DIR first so the template, fonts and scripts are in place (it won't overwrite data.json
if you unpack afterwards; unpack overwrites whatever data.json is there).
"""
import base64, json, pathlib, re, sys

src, site = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
page = src.read_text()
m_data = re.search(r"const WL = (\{.*?\});\s*\nconst IMG = ", page, re.S)
m_img = re.search(r"const IMG = (\{.*?\});\s*\n</script>", page, re.S)
if not (m_data and m_img): sys.exit("this doesn't look like a wishlink file built with --inline")
data = json.loads(m_data.group(1))
imgs = json.loads(m_img.group(1))
(site / "img").mkdir(parents=True, exist_ok=True)
n = 0
for key, uri in imgs.items():
    if not uri.startswith("data:"):
        sys.exit("images in this file are links, not embedded; it was built without --inline")
    (site / "img" / f"{key}.webp").write_bytes(base64.b64decode(uri.split(",", 1)[1])); n += 1
(site / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
print(f"restored {len(data.get('wishes', []))} products and {n} images into {site}")
