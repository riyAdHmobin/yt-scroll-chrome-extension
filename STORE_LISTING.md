# Chrome Web Store listing

Text to paste into the Chrome Web Store developer dashboard
(https://chrome.google.com/webstore/devconsole). Upload `dist/split-scroll-<version>.zip`
built by `scripts/package.sh`.

## Store listing tab

**Name** (comes from manifest.json): Split Scroll for YouTube

**Summary** (from manifest `description`, max 132 chars):
Scroll the video column and the recommendations sidebar independently on YouTube watch pages.

**Category:** Tools (or Accessibility)

**Description:**

Read the comments without losing your place in the recommendations, or browse
the sidebar while the description stays where you left it.

Split Scroll for YouTube gives the two columns of a YouTube video page their own
scrolling:

• Left column (video, description, comments) scrolls on its own, with no visible scrollbar
• Right column (recommendations, playlists, chat panels) scrolls on its own
• Works as you move between videos, no page reload needed
• Turns itself off in theater mode, fullscreen and narrow windows, where YouTube's normal layout is better

Lightweight: just a stylesheet. No settings, no tracking, no data collected,
no special permissions.

Not affiliated with or endorsed by YouTube or Google.

**Images you need to make:**
- Screenshots: at least 1, up to 5, 1280×800 (or 640×400) PNG/JPEG. Take them
  of a watch page with each column scrolled to a different place.
- Small promo tile: 440×280 (optional but recommended).
- Store icon: 128×128, use `extension/icons/icon-128.png`.

## Privacy practices tab

**Single purpose:**
Lets the user scroll the main video column and the sidebar on YouTube watch
pages independently of each other.

**Permission justification:**
- Host access `https://www.youtube.com/*` (content script): needed to apply the
  stylesheet that changes the scrolling layout of YouTube watch pages. Nothing
  else is read or changed.

**Remote code:** No, I am not using remote code.

**Data usage:** Collects no user data. Tick none of the data categories, then
certify the three disclosures (not sold, not used for unrelated purposes, not
used for creditworthiness).

**Privacy policy URL:** not required when no user data is collected.
