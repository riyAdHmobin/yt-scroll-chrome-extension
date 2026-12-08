# Split Scroll for YouTube

A Chrome extension that lets the two columns of a YouTube video page scroll
independently: the video side (player, description, comments) and the sidebar
(recommendations, playlists, panels).

![Split Scroll for YouTube](store/promo-marquee-1400x560.png)

- Read deep into the comments without the recommendations moving.
- Browse the sidebar while the video stays on screen.
- The video column scrolls without a visible scrollbar; the sidebar keeps a thin one.
- Turns itself off in theater mode, fullscreen and narrow windows, where YouTube's
  normal layout works better.
- Keeps working as you move from video to video, with no page reload.

## Privacy

The extension is a single stylesheet. It has no JavaScript, no settings, no
network requests and collects no data. Its only access is to apply that
stylesheet on `www.youtube.com` pages.

## Install from source

1. Clone this repo.
2. Open `chrome://extensions` and turn on **Developer mode**.
3. Click **Load unpacked** and select the `extension/` folder.

After changing files, click the reload icon on the extension's card and refresh
the YouTube tab.

## How it works

On the watch page, `extension/split-scroll.css` fixes the height of YouTube's
`#columns` container to the window (minus the top bar) and gives `#primary` and
`#secondary` their own `overflow-y: auto`. Every rule is scoped to
`ytd-watch-flexy[is-two-columns_]:not([theater]):not([fullscreen])`, so it only
applies in the side-by-side layout.

## Project layout

| Path | What it is |
| --- | --- |
| `extension/` | The extension itself (manifest, stylesheet, icons). This folder is what gets zipped. |
| `scripts/package.sh` | Builds `dist/split-scroll-<version>.zip` for the Chrome Web Store. |
| `scripts/make_icons.py` | Regenerates the icons (needs Pillow). |
| `scripts/make_store_assets.py` | Regenerates the store screenshots and promo images in `store/` (needs Pillow and Noto Sans). |
| `STORE_LISTING.md` | Text for the Chrome Web Store listing and privacy form. |

## Releasing

1. Bump `version` in `extension/manifest.json`.
2. Run `scripts/package.sh`.
3. Upload the zip from `dist/` in the Chrome Web Store developer dashboard.

---

Not affiliated with or endorsed by YouTube or Google.
