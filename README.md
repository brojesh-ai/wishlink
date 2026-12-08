# wishlink

![wishlink](footer.png)

Your own wishlist website, built and kept up to date by Claude. Send it a product link or a photo; it finds the Indian price, where to buy it, a short description, why it's worth owning, buy links and clean photos, and keeps a running ₹ total of what it takes to own it all.

**[Download the skill](https://brojesh-ai.github.io/wishlink/wishlink.skill)** · **[See an empty wishlink](https://brojesh-ai.github.io/wishlink/)**

## Set up (once)
1. Download **wishlink.skill** (link above) and add it to Claude as a skill. Claude's settings let you upload skills; if your account doesn't show that option, the skill can't be added yet.
2. In Claude, create a **Project** (call it "Wishlist") and do all your wishlink chats inside it. That's how your list carries over from one chat to the next.
3. In that Project, type: **"Start my wishlink"**. Claude asks what name to show in the browser tab, then gives you your empty page and a link to it.

## Add things you want
- Paste a product link from any store. You can send several at once.
- No link? Send a photo or a screenshot instead.
- Claude finds the Indian price, where you can buy it in India, a short description, why it's worth owning, buy links and clean product photos. Then it updates your page and the ₹ total.

## Keep it up to date
- Bought something? Say **"I bought the Fossil watch"** and it moves to the **Own** tab.
- To fix or remove something, just say so: "change the price to ₹4,500", "remove the toothbrush", "move this to Home".

## Share it
- Your page has a link you can share, and it stays the same after every update.
- Want a permanent web address? Ask Claude to put it on GitHub Pages. You'll need a free GitHub account.
- The **download skill** button at the bottom of every wishlink lets anyone who visits make their own. Sharing is caring.

## Tips
- Amazon pages often can't be opened by Claude. With an Amazon link, also send a screenshot of the product.
- For prices that are estimated or converted from another currency, the page says so.
- Open it on your phone. It's designed for that.
- Chatting outside the Project? Claude won't find your saved list there and will start a fresh one.

## What's in this repository
- `wishlink.skill` — the skill, ready to add to Claude
- `SKILL.md`, `GUIDE.md`, `template.html` and the scripts — what's inside the skill, for anyone curious
- `index.html` — an empty wishlink, live at [brojesh-ai.github.io/wishlink](https://brojesh-ai.github.io/wishlink/)
- `teaser.mp4` — a 23-second look at it

Made by [Brajesh Sen](https://github.com/brojesh-ai).
