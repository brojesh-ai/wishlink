"""Create a new, empty wishlink site folder.

  python new_site.py SITE_DIR [--owner "First name"]

Copies the template, fonts and scripts next to an empty data.json, then builds index.html.
Safe to re-run on an existing site: it refreshes template/fonts/scripts and the downloadable
wishlink.skill, and leaves data.json and img/ alone.
"""
import argparse, datetime, json, pathlib, shutil, subprocess, sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("site"); ap.add_argument("--owner", default="")
a = ap.parse_args()
site = pathlib.Path(a.site).resolve()
(site / "img").mkdir(parents=True, exist_ok=True)
(site / "tools").mkdir(exist_ok=True)
shutil.copytree(SKILL / "assets" / "fonts", site / "fonts", dirs_exist_ok=True)
shutil.copy(SKILL / "assets" / "template.html", site / "template.html")
shutil.copy(SKILL / "scripts" / "build.py", site / "build.py")
for f in ("process.py", "unpack.py"):
    shutil.copy(SKILL / "scripts" / f, site / "tools" / f)
(site / ".nojekyll").touch()

# a copy of this skill, offered on the page as "Download the skill"
import zipfile
with zipfile.ZipFile(site / "wishlink.skill", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(SKILL.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".skill":
            z.write(f, pathlib.Path("wishlink") / f.relative_to(SKILL))
(site / ".gitignore").write_text("raw/\n__pycache__/\n")

if not (site / "data.json").exists():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
    data = {"owner": a.owner, "updated": now.isoformat(timespec="seconds"),
            "fx": {"USD": 93, "EUR": 108, "GBP": 122, "CHF": 109, "JPY": 0.62}, "wishes": []}
    (site / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    who = f"{a.owner}'s" if a.owner else "My"
    (site / "README.md").write_text(f"""# wishlink

{who} list of things I want, eventually, with a running ₹ total of what it takes to own it all.

Products are added by sending Claude a product link or a photo. Claude fills in the details,
photos and Indian price, rebuilds the page and republishes it.

- `data.json` — the list (newest first; `"owned": true` moves a product to the Own tab)
- `img/` — product images, `<key>_hero.webp` (cut-out) and `<key>_s1..s3.webp` (product page)
- `python build.py` — rebuilds `index.html`; `python build.py --inline wishlink.html` makes one self-contained file

---

""" + (SKILL / "GUIDE.md").read_text())
r = subprocess.run([sys.executable, str(site / "build.py")], capture_output=True, text=True)
print(r.stdout.strip() or r.stderr.strip())
print(f"site ready at {site}")
