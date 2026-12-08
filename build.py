"""Build a wishlink site from data.json + template.html.

  python build.py                 -> index.html for a hosted site (images load from img/)
  python build.py --inline FILE   -> one self-contained HTML file (images and fonts embedded)

Run it from anywhere; paths are relative to this file's folder (the site folder).
"""
import base64, html as H, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()

data = json.loads((ROOT / "data.json").read_text())
data.setdefault("wishes", [])
keys = set()
for w in data["wishes"]:
    keys.add(w["hero"]); keys.update(g[0] for g in (w.get("shots") or w.get("gallery") or []))
missing = sorted(k for k in keys if not (ROOT / "img" / f"{k}.webp").exists())
if missing: sys.exit(f"missing images in img/: {missing}")

inline = "--inline" in sys.argv
out = pathlib.Path(sys.argv[sys.argv.index("--inline") + 1]) if inline else ROOT / "index.html"
img = {k: ("data:image/webp;base64," + b64(ROOT / "img" / f"{k}.webp")) if inline else f"img/{k}.webp" for k in sorted(keys)}

def face(family, file, weight, style="normal", rng=None):
    src = f"url(data:font/woff2;base64,{b64(ROOT/'fonts'/file)})" if inline else f"url(fonts/{file})"
    r = f"unicode-range:{rng};" if rng else ""
    return f'@font-face{{font-family:"{family}";src:{src} format("woff2");font-weight:{weight};font-style:{style};font-display:swap;{r}}}'
fonts = "".join([
    face("Inter Tight", "inter-tight-latin-wght-normal.woff2", "100 900"),
    face("Inter Tight", "inter-tight-latin-ext-wght-normal-rupee.woff2", "100 900", rng="U+20B9"),
    face("Instrument Serif", "instrument-serif-latin-400-italic.woff2", "400", "italic"),
    face("Geist Mono", "geist-mono-latin-400-normal.woff2", "400"),
    face("Geist Mono", "geist-mono-latin-500-normal.woff2", "500 700"),
    face("Geist Mono", "geist-mono-latin-ext-400-normal-rupee.woff2", "400", rng="U+20B9"),
    face("Geist Mono", "geist-mono-latin-ext-500-normal-rupee.woff2", "500 700", rng="U+20B9"),
])
owner = (data.get("owner") or "").strip()
title = f"wishlink · {owner}" if owner else "wishlink"

page = (ROOT / "template.html").read_text()
page = page.replace("/*__TITLE__*/", H.escape(title))
page = page.replace("/*__FONTS__*/", fonts)
page = page.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
page = page.replace("/*__IMG__*/", json.dumps(img))
skill = ROOT / "wishlink.skill"   # the skill itself, so visitors can make their own wishlink
if skill.exists():
    href = ("data:application/zip;base64," + b64(skill)) if inline else "wishlink.skill"
    icon = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M10 3v10M5.5 8.5 10 13l4.5-4.5M4 16.5h12"/></svg>')
    page = page.replace("<!--__SKILL__-->", f'<a class="getskill" href="{href}" download="wishlink.skill">{icon}'
                        f'download skill<small>{skill.stat().st_size // 1000} KB</small></a>')
out.write_text(page)
wants = [w for w in data["wishes"] if not w.get("owned")]
owned = [w for w in data["wishes"] if w.get("owned")]
print(f"{out.name}: {out.stat().st_size/1e3:.0f} KB · {len(wants)} wishes ₹{sum(w['price'] for w in wants):,}"
      f" · {len(owned)} owned ₹{sum(w['price'] for w in owned):,}")
