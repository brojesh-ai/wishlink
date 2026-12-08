"""Turn downloaded product photos into wishlink's consistent images (webp, saved in img/).

  python tools/process.py KEY --hero RAW [--tol 14] [--holes 0] [--pad 0.08] [--rembg]
                              --shot RAW[:photo|:cut|:fit] [--shot ...]

  KEY      short lowercase key for the product, e.g. fossil  -> img/fossil_hero.webp, img/fossil_s1.webp ...
  --hero   the cleanest packshot (plain white/grey background). It is cut out onto transparency,
           trimmed and centred on a square. Used on the category cards and product grid.
  --shot   2-3 photos for the product page, in order:
             :photo (default) full-bleed lifestyle / on-wrist / in-room photo
             :cut   cut out like the hero (for a second packshot angle)
             :fit   whole image shown on white, nothing cropped (for packshots you can't cut cleanly)
  --tol    background tolerance for the cut-out (raise to 20-30 for off-white or noisy backgrounds)
  --holes  also clear enclosed background areas larger than this many pixels (e.g. inside a handle)
  --rembg  use the rembg model for busy backgrounds (pip install rembg onnxruntime)

Prints the "hero" and "shots" values to paste into data.json.
"""
import argparse, json, pathlib, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SITE = pathlib.Path(__file__).resolve().parent.parent
KIND = {"photo": 0, "cut": 1, "fit": 2}


def cutout(path, tol=14, holes=0, use_rembg=False):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        if np.array(im)[..., 3].min() < 250:  # already transparent
            return im
    if use_rembg:
        from rembg import remove
        return remove(im.convert("RGB"))
    rgb = np.array(im.convert("RGB")).astype(int)
    corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3),
                              rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, 0)
    near = np.abs(rgb - bg).max(2) < tol
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    mask_bg = np.isin(lab, list(border))
    if holes:
        sizes = ndimage.sum(near, lab, range(1, lab.max() + 1))
        mask_bg |= np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz > holes])
    alpha = Image.fromarray(np.where(mask_bg, 0, 255).astype(np.uint8))
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGB"); out.putalpha(alpha)
    return out


def trim_pad(im, pad=0.08, size=1000):
    bbox = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    if not bbox: sys.exit("cut-out came out empty: try a higher --tol, --rembg, or use :fit")
    im = im.crop(bbox)
    w, h = im.size; s = int(max(w, h) * (1 + 2 * pad))
    can = Image.new("RGBA", (s, s), (0, 0, 0, 0)); can.paste(im, ((s - w) // 2, (s - h) // 2), im)
    return can.resize((size, size), Image.LANCZOS)


def photo(path, maxside=1200):
    im = Image.open(path).convert("RGB"); im.thumbnail((maxside, maxside), Image.LANCZOS); return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("key"); ap.add_argument("--hero", required=True)
    ap.add_argument("--shot", action="append", default=[])
    ap.add_argument("--tol", type=int, default=14); ap.add_argument("--holes", type=int, default=0)
    ap.add_argument("--pad", type=float, default=0.08); ap.add_argument("--rembg", action="store_true")
    a = ap.parse_args()
    out = SITE / "img"; out.mkdir(exist_ok=True)
    trim_pad(cutout(a.hero, a.tol, a.holes, a.rembg), pad=a.pad).save(out / f"{a.key}_hero.webp", quality=86)
    shots = []
    for i, spec in enumerate(a.shot, 1):
        path, _, kind = spec.rpartition(":") if spec.rsplit(":", 1)[-1] in KIND else (spec, "", "photo")
        k = f"{a.key}_s{i}"
        if kind == "cut":
            trim_pad(cutout(path, a.tol, a.holes, a.rembg), pad=0.12, size=1100).save(out / f"{k}.webp", quality=82)
        else:
            photo(path).save(out / f"{k}.webp", quality=82)
        shots.append([k, KIND[kind]])
    print(json.dumps({"hero": f"{a.key}_hero", "shots": shots}))
