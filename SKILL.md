---
name: wishlink
description: Build and keep updating a personal wishlist website (wishlink) from product links or photos sent in chat — Indian prices, a running ₹ total, clean cut-out images. Use when someone wants to start a wishlink or sends a product to add to theirs.
---

# wishlink

A phone-first, single-page wishlist: every product the person wants, grouped by category, with a running ₹ total of
what it takes to own it all. They send a product link (or a photo/screenshot); you fill in everything else, rebuild
the page and republish it. Things they've bought move to the **Own** tab.

Views: **Category** (stacked colour cards that cycle product cut-outs) · **Product** (shuffled grid, filter & sort) ·
**Own** ("got it, finally"). Main heading is "wanted, eventually". Product page: 2–3 photos, price, India
availability, a short description, why own one, and buy links. Footer: the big "wishlink." wordmark, then "sharing is caring" with two clinking bottles, "by Brajesh Sen",
and a "download skill" button (it downloads this skill, so visitors can make their own) — keep all of it.

Everything lives in one **site folder**:

```
data.json      the list (owner, updated, fx rates, wishes[] newest first)
img/           <key>_hero.webp (cut-out) + <key>_s1..s3.webp (product page)
template.html  fonts/  build.py  tools/process.py  tools/unpack.py
index.html     the built page (for GitHub Pages)
wishlink.skill copy of this skill, offered by the footer's "download skill" button
```

Skill scripts are in `scripts/` next to this file (`SKILL_DIR` below).
`GUIDE.md` next to this file is the short how-to for the person. Share it (in your reply, as written) when a new
wishlink is started, and whenever they ask how wishlink works, what they can do with it, or how to share it.

## 1. Find the person's site (every time, before anything else)

Check in this order and use the first that exists:

1. **GitHub repo** — the project's instructions/docs, memory, or the person mention a repo (e.g. `user/wishlink`).
   Clone it; it is the source of truth. Run `python SKILL_DIR/scripts/new_site.py <clone>` once to refresh the template
   and scripts (it never touches `data.json` or `img/`).
2. **Saved file** — a `wishlink/wishlink.html` doc in the attached Project, a wishlink artifact from an earlier chat,
   or a `wishlink.html` the person attached. Rebuild the folder from it:
   `python SKILL_DIR/scripts/new_site.py site && python site/tools/unpack.py wishlink.html site`
3. **Nothing found** → it's a new wishlink. Ask one short question: what name should show in the browser tab
   (optional; the page itself just says "wishlink")? Then `python SKILL_DIR/scripts/new_site.py site --owner "Name"`.
   If they sent products in the same message, carry on and add them; otherwise publish the empty site (it shows
   "Nothing here yet. Send a link or a photo of something you want."). Either way, end that first reply with the
   "Add things you want", "Keep it up to date", "Share it" and "Tips" sections of GUIDE.md, so they know what to do
   next. If the chat isn't inside a Project, also tell them to make one and keep their wishlink chats there.

## 2. Add a product

For each link or photo the person sends:

**Research** (WebFetch the link, WebSearch for the rest). Amazon pages (amazon.in, amzn.in) usually can't be fetched —
search the product name on other retailers or the brand site instead; if no source has photos, ask for a screenshot.
Find:
- exact name and brand; a sensible category (`Tech`, `Home`, `Wear`, `Everyday` — reuse existing ones; add a new one
  only if nothing fits) and a short sub-category (`Watch`, `Audio`, `Decor`…)
- **price in ₹**: the Indian retail price when sold in India (`"india": "in"`). Otherwise convert the source price at
  the `fx` rates in data.json (`"india": "import"`, `"orig": "€21.95"`); update fx if it's clearly stale. If only
  announced/unknown, estimate and say so in `orig` (e.g. `"about $60, estimated"`).
- `indiaNote`: one line on where/how to get it in India (and stock status; set `"stock": false` if sold out)
- 1–3 buy links, best first (official store, then a major Indian retailer). An Amazon.in search URL is fine as a fallback.
- photos: one clean packshot on a plain background (→ hero) and 2–3 for the product page (lifestyle, on-wrist, in-room,
  other angles). Use the largest versions from the brand or retailer page.

**Images.** Download into `site/raw/` (git-ignored) with curl. If downloads are blocked from the shell, use photos the
person attached, or ask them to send 2–3. Then:

```
python site/tools/process.py <key> --hero raw/a.jpg --shot raw/b.jpg:photo --shot raw/c.jpg:cut --shot raw/d.jpg:fit
```
`key` = short lowercase word (`fossil`, `airpods`), unique in img/. The script prints the `hero` and `shots` values for
data.json. **Look at `img/<key>_hero.webp` before moving on** — if background is left behind, retry with `--tol 25`,
`--holes 2000` (enclosed gaps) or `--rembg` (busy backgrounds; `pip install rembg onnxruntime`); for a shot that won't
cut cleanly use `:fit`.

**Write the entry** and insert it at the **top** of `wishes`; set top-level `updated` to now (ISO with +05:30):

```json
{"id": "fossil-carraway-automatic-me3272", "added": "2026-12-08T11:17:02+05:30",
 "name": "Carraway Automatic ME3272", "brand": "Fossil", "cat": "Wear", "sub": "Watch",
 "price": 19995, "orig": null, "india": "in", "indiaNote": "Sold by Just In Time at ₹19,995",
 "desc": "A rectangular automatic dress watch: a steel case with a cream dial, Roman numerals and a skeleton window that shows the movement turning, on a brown croco-embossed leather strap.",
 "why": "A tank-style watch that feels vintage and needs no battery. You can watch the gears work.",
 "links": [{"store": "Just In Time", "note": "₹19,995", "url": "https://…"},
           {"store": "Amazon.in", "note": "Search listings", "url": "https://www.amazon.in/s?k=fossil+carraway+me3272"}],
 "hero": "fossil_hero", "shots": [["fossil_s1", 0], ["fossil_s2", 1], ["fossil_s3", 2]]}
```
Voice: `desc` = what it is, concretely, 1–2 sentences, no marketing words. `why` = why someone would want to own one,
plain and a little personal, 1–2 sentences, "you" not "I". No specs table.

**Other requests**
- "I bought X" / a list of things they own → set `"owned": true` on the entry (or add it with `owned: true`; price is
  what they paid if they say so). Owned items show under Own and drop out of the total.
- Remove / fix price / change category → edit data.json directly.

## 3. Build, publish, save

```
python site/build.py                              # index.html (hosted; images load from img/)
python site/build.py --inline site/wishlink.html  # one self-contained file: the shareable page AND the backup
```
The build fails loudly if an image is missing. It prints the totals; quote them back.

Publish to wherever the site already lives; for a new site, default to the artifact:
- **Artifact** (no setup): publish `wishlink.html` as an HTML artifact. On later updates, revise **the same**
  artifact so the link stays the same.
- **GitHub Pages** (if they have a repo with push access): commit data.json, img/, index.html, wishlink.skill and push. Pages should
  serve the branch root; it republishes in about a minute. Offer this when they want a permanent public URL.
- Otherwise send `wishlink.html` as a file.

**Save state** so the next chat can continue: if there's no GitHub repo and the chat is in a Project, write
`wishlink.html` to the Project as `wishlink/wishlink.html` (project_write with local_path). It holds every product
and image; step 1 restores from it.

## 4. Check, then reply

Open the built page in a phone-sized viewport (390×844) and look at it: the new product's cut-out on its category card,
its product page, the ₹ total. Then reply in two or three lines: what was added (name, ₹ price, India or import),
the new total, and anything estimated or still missing (e.g. "needs a photo"). Don't recap the steps.
