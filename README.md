# Website Explorer

[![Discovery engine](https://github.com/Cambric-software/web-explorer/actions/workflows/discover.yml/badge.svg)](https://github.com/Cambric-software/web-explorer/actions/workflows/discover.yml)

**Discover the Internet Again.** One click takes you somewhere new: an
independent, working website found by a robot or hand-picked from curated
lists, checked, and sorted into a category.

Live at **[cambric-software.github.io/web-explorer](https://cambric-software.github.io/web-explorer/)**.
It runs entirely on free GitHub hosting, with no server, no accounts, and no paid
services.

> **Proprietary.** Copyright (c) 2026 Cambric Software. All rights reserved.
> Not open source. See [LICENSE](LICENSE).

---

## Table of contents

- [What this is](#what-this-is)
- [State of the project](#state-of-the-project)
- [Features](#features)
- [The discovery robot](#the-discovery-robot)
- [Verification checks](#verification-checks)
- [Categories](#categories)
- [Control room](#control-room)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Server version](#server-version)
- [What it is not](#what-it-is-not)
- [Licence](#licence)

---

## What this is

Website Explorer is a website discovery platform that grows by itself:

```text
Discover → Verify → Store → Categorize → Serve → Discover more
```

A robot on GitHub Actions finds candidate websites, checks that each one really
works, writes a name and description, sorts it into a category, and publishes
the result to the website. Visitors press **EXPLORE →** and get one of them.

Built by **Cambric Software & Hardware Studios**. Founder: Asser Karim.

## State of the project

| Part | Where | State |
|---|---|---|
| Website | `docs/` | Live on GitHub Pages; plain HTML, CSS and JavaScript |
| Discovery robot (v4) | `engine/crawl.py` | Runs every hour and on demand |
| Preview pictures | `engine/screenshots.py` | Captures up to 200 new pictures per run |
| Search-engine pages, RSS | `engine/publish.py` | Rebuilt on every run |
| Wake-up trigger | Cloudflare Worker `web-explorer-cron` | Calls the workflow every hour at :17 |
| Tests | `tests/` | Node route tests and Python robot tests |
| Database | `docs/data/sites.json` | Verified sites shown to visitors; unreviewed sites hidden |

## Features

**Exploring**
- One-click **EXPLORE →** with category and era filters (*Older than Google*,
  1990s, 2000s, 2010s, 2020s).
- 🎲 Surprise category, mood presets, swipe-to-explore on phones, and keyboard
  shortcuts (`E` / arrows explore, `Space` next, `L` / `G` / `D` vote, `B`
  favorite, `O` open, `M` similar site, `N` next in the Stumble Bar, `/`
  search, `R` surprise, `?` help). Shortcuts can be turned off in Settings.
- Site of the day and Daily Mystery, both picked from the visitor's local date
  so everyone sees the same site on the same day.
- Rank progress from **Explorer** to **Legendary Explorer** (Scout, Navigator,
  Pathfinder, Adventurer, Master Explorer, Internet Cartographer on the way).

**Browsing**
- Search by name, description and address; filter by category (with counts),
  language, era, vibe, technology, feed availability and tending freshness;
  sort by newest, A–Z, or oldest archived.
- A preview picture for each site (with a generated fallback card) and an
  "online since" year from the Internet Archive.
- A graveyard of websites that stopped working.
- **Stumble Bar**: preview a website inside the page with Next, Gem and Save
  buttons. Websites that refuse previews open in a new tab.
- **Time Warp** slider (1994–2026): restyles the site like the web of that era
  (Web 1.0, Y2K, Web 2.0) and shows only websites that already existed then.
- **Vibe Journeys**: seven themed trails of 8 websites (Digital Garden
  Pilgrimage, The Artisan's Workshop, Field Notes & Deep Lore, Interactive
  Canvas & Web Toys, Web 1.0 Preserved Relics, Freshly Cataloged Finds,
  Delightful Anomalies) walked one stop at a time in the Stumble Bar. New
  trails are reshuffled weekly.
- **Galaxy map**: every website is a star, grouped into constellations by
  category. Drag, zoom and click a star to visit it.
- **Hall of Fame · Top 25**: a personal ranking from your own votes. Votes stay
  in your browser.
- **Arcade Mode**: optional little 8-bit sound effects for exploring, voting
  and saving (turn on in Settings; sounds are made in your browser, no files).
- **Explorer Passport & Badges**: a personal passport page with your rank,
  stats, category stamps and 16 badges to unlock. Stored only in your browser.
- **Daily Mystery & Calendar**: a date-seeded website puzzle with clues,
  scoring, past-day replay and browser-local progress.
- **Vibe Check & Tech Tags**: mood and technology labels with Browse filters.
- **Themes & Ambient Lounge**: Original, Library index and Terminal layouts,
  all keeping the original palette and fonts. Optional chill mode and locally
  generated Soft rain / Slow drift audio with a volume slider. Choices save
  immediately, but audio always needs an explicit Play click and stops when the
  tab is hidden. No downloads or paid services.

**Keeping**
- Votes: 👍 Like +1, ❤️ Hidden Gem +3, 👎 Dislike −1. ⭐ Favorite saves a site
  in your favorites.
- Favorites, named lists, shareable list links, and export to browser
  bookmarks.
- Settings, backup, and restore. Export includes theme, chill mode, ambient
  sound, Time Warp and badges; old backups still import. Reset clears all saved
  data in the browser. Everything stays in the visitor's own browser.

**Being found**
- A page per category, sitemap, RSS feed, share previews, an embeddable
  "site of the day" widget, and installable app support.

Visitors only see websites marked **verified**. Unreviewed sites wait hidden
in the control room until the owner approves them.

## The discovery robot

Defined in [`.github/workflows/discover.yml`](.github/workflows/discover.yml).
It runs every hour at :17, started by a free Cloudflare Worker
(`web-explorer-cron`) that calls the workflow. GitHub's own hourly schedule
stays as a backup and the robot skips a run that starts under an hour after the
last one. It also runs when started by hand from the Actions tab or the control
room, and when a GitHub issue is opened or labelled. The repository is public,
so GitHub Actions usage is free for standard GitHub-hosted runners.

Each run does these jobs:

1. **Clean**: merges duplicates. One website per domain, whatever the
   `http`/`https`, `www`/`m.`, port, page path, or tracking tags. Two domains
   with the same name and description count as one website.
2. **Discover**: gathers candidates from rotating topic pages on small-web
   hosts, curated awesome lists, indie directories, webrings and link lists,
   plus visitor suggestions sent through the Nominate a Website form (stored
   in Supabase). Topics cover tools, science, history, maps, music, design,
   nature, food, learning, games and more (126 topics, 266 rotating hub pages). The robot rejects blogs, pure course pages, news,
   corporate sites, adult or profane content, and pages with generic or
   placeholder names. At most 35 new websites are accepted per run, with a cap
   of 8 per category and platform caps so one host cannot fill the list. GitHub
   issues are not read by the robot yet; a site from an issue must be added by
   hand.
3. **Deep crawl**: visits 25 known websites and their link pages, blogrolls and
   webrings to find more of the independent web.
4. **Recheck**: revisits every website not checked in 30 days (then the
   oldest), up to 200 per run, and moves a website to the graveyard after 3
   failed checks in a row. Hand-locked sites are reported only, never changed.
5. **Safety**: compares every website with the free URLhaus malware list and
   re-scans pages for unsafe content. Problem websites are flagged and hidden.
6. **Topics**: hard-rejects furry, adult and fetish topics with `BLOCKED_WORDS`.
   Sensitive topics found with `SOFT_WORDS` are saved as **unreviewed** and stay
   hidden until the owner checks them. Clean finds are saved as **verified** by
   the robot and show up by themselves.
7. **Archive**: looks up the earliest Internet Archive snapshot of each website
   (host and www host, 200 HTML pages) for up to 80 websites per run.

Websites edited in the control room or added by hand are **hand-checked**:
their name, description and category are locked from the robot. The owner also
adds small apps, tools and games by hand from curated awesome lists after a
safety and topic check.

Every run is logged in `docs/data/stats.json`. The file keeps the last 30 runs
and a short daily history.

**Names and descriptions.** The robot decodes symbols, removes filler such as
"Home |", "Welcome to", platform names (Substack, WordPress…) or a bare
domain, prefers the site's own name, skips cookie banners and keyword lists,
and shortens long text at the end of a sentence.

## Verification checks

A candidate found by the robot is stored only if it passes all of these:

| Check | Rule |
|---|---|
| Responds | HTTP 200, HTML page |
| Fast | Loads within 8 seconds |
| Not parked | No "domain for sale", "coming soon", default server pages |
| Not blocked | No bot walls, error pages, or "page not found" |
| Real content | At least 40 words of visible text |
| Unique | Its domain is not already stored |
| Safe | No gambling, adult, drug, piracy, or scam signals; big platforms, banned hosts and link shorteners excluded |
| Topic | Furry, adult and fetish topics are rejected. Sensitive topics (religion, politics, health, romance and similar) are saved as unreviewed and stay hidden until the owner checks them |
| Category | Must clearly fit one of the catalog categories |

## Categories

Art, Creative, Curiosities, Developer, Games, Retro, Tools, and Technology.
The automatic crawler does not add blogs, education, news, communities,
personal, business, or science pages. Technology mostly comes from small tools
and products added by hand from curated lists.

The robot reads only what a visitor sees: the title, the description, headings
and visible text, never code, scripts, menus or footers. Words with more than
one meaning ("api", "code", "ai") count only in the name, description and
headings. The title counts most, then the description, then headings, then body
text. Some addresses add a hint (for example `neocities.org` → Retro, `itch.io`
→ Games). When no category clearly wins, the website is rejected as "unsure
category" instead of being placed in a wrong one.

## Control room

A private page for the owner. It is not linked anywhere; open it by clicking
the logo five times quickly or typing `cambric` on the site.

- **Password-protected.** Only a SHA-256 fingerprint of the password is in the
  code, never the password itself.
- **Locked GitHub key.** On first use the owner pastes a GitHub key once. It is
  encrypted with the password (PBKDF2, 600,000 rounds, AES-256-GCM) and saved
  as `docs/data/admin-key.json`. After that only the password is needed, on any
  device.
- **Moderation queue.** Every website appears as a card with its preview
  picture and an editable name, description, and category. Each one is
  *Unreviewed* (hidden from visitors), *Verified safe* (shown), or *Flagged*
  (hidden). Only verified websites appear on the public site, category pages
  and feed.
- **Batch actions.** Select many cards and approve, flag, lock, unlock, or
  delete them at once. Filter by review state, category, status, or unsure
  category.
- Retire, revive, delete, or add websites; start the robot; view recent runs;
  delete every website.
- Websites edited by hand are marked 🔒 and the robot will not overwrite them.
  Saving replays only your changes on top of the newest database, so websites
  the robot found in the meantime are kept.

## Repository layout

```text
docs/                    The website served by GitHub Pages
  data/sites.json        Website database
  data/stats.json        Discovery statistics and run log
  data/blocked.json      Blocked domains and brick registry
  admin.html, admin.js   Control room
  categories/            Generated category pages (verified sites only)
  sw.js                  Service worker and offline cache
  embed.html, embed.js   Site-of-the-day widget
engine/
  crawl.py               Discovery, verification, sorting, topic filter, rechecks
  screenshots.py         Preview pictures (up to 200 new per run)
  publish.py             Category pages, sitemap, robots.txt, RSS
tests/                   Node site tests and Python robot tests
.github/workflows/       The hourly robot workflow
backend/, frontend/      Old full server version (FastAPI + React + Docker)
```

## Quick start

The website needs nothing installed. To run the robot locally you need Python
3.12 with Pillow (for preview pictures), and Node.js 24 for the site tests:

```powershell
python -m unittest discover -s tests
node --test tests/*.test.cjs
python engine/crawl.py
python engine/screenshots.py
python engine/publish.py
```

Preview the site from `docs/`:

```powershell
python -m http.server 8000 --directory docs
```

## Server version

`backend/`, `frontend/`, and `docker-compose.yml` hold a full-featured version
with FastAPI, PostgreSQL, Redis, Celery, and user accounts. Copy
`.env.example` to `.env` and run:

```powershell
docker compose up --build
```

Never commit the real `.env`.

## What it is not

- Not a search engine. It holds a curated, growing collection, not the whole
  web.
- Not a safety guarantee. Checks look for warning signs; they cannot prove a
  website is safe.
- Not an account system. Visitor data stays in each visitor's browser.

## Licence

This is proprietary software; the source is published for inspection and
personal use under the terms in [LICENSE](LICENSE).
