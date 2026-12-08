# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

This is a Chrome extension (Manifest V3) that makes `#primary` and `#secondary` on YouTube's watch page scroll on their own. It lives in `extension/` and is plain files with no build step. To try it, load `extension/` unpacked at `chrome://extensions` with Developer mode on, then click reload there after changes. There's no package.json, linter or test suite.

Release to the Chrome Web Store:
- `scripts/package.sh` builds `dist/split-scroll-<version>.zip` (version read from the manifest; `dist/` is gitignored). Bump `version` in `extension/manifest.json` before every upload.
- `scripts/make_icons.py` (needs Pillow) regenerates `extension/icons/icon-*.png`. The icon deliberately avoids YouTube's logo and red for store branding policy; keep it that way.
- `STORE_LISTING.md` holds the dashboard text (description, single purpose, permission justification, privacy answers). Keep it in sync if permissions or behavior change.

It is CSS only: `extension/split-scroll.css` is injected on all youtube.com pages. Its selectors are scoped to `ytd-watch-flexy[is-two-columns_]:not([theater]):not([fullscreen])`, so it only applies on the default two-column watch layout and survives YouTube's in-place navigation without any JS.

## `resources/`: reference DOM snapshots (not source)

- `resources/page.html` (~5.7 MB): a full saved copy of a YouTube watch page (`<html>` root, including YouTube's own `<script>` tags).
- `resources/sections.html` (~1.2 MB): only the `#columns` subtree of `ytd-watch-flexy`, which is the main watch-page layout.

These are captured from the live site so selectors can be written against them. Don't edit them, and don't load them as runtime code. They're too large to read whole, so use `grep`/`grep -o` for targeted searches.

Watch-page structure in the snapshot that matters for content-script selectors:

- `#columns` → `#primary` (`#player`, `#below` holding `#meta`/`#description` and `ytd-comments#comments`) and `#secondary` → `#secondary-inner` (`#panels`, `ytd-playlist-panel-renderer#playlist`, `#related`).
- Engagement panels are `ytd-engagement-panel-section-list-renderer` elements, identified by `target-id`, e.g. `engagement-panel-comments-section`, `engagement-panel-searchable-transcript`, `engagement-panel-structured-description`, `engagement-panel-macro-markers-auto-chapters`.
- YouTube uses Polymer/shady-DOM custom elements (`ytd-*`, `yt-*`). Many IDs such as `#description` repeat across the page, so scope selectors through a parent element or the element tag instead of relying on a bare `#id`.
- YouTube is an SPA, so the watch page loads in place without a full page reload. Content scripts need to handle that (for example YouTube's `yt-navigate-finish` event or a `MutationObserver`) rather than running only once at load.
