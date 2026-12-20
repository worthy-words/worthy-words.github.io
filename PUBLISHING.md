# Publishing on Worthy Words

This guide is for anyone who publishes on the site: a person using GitHub in a browser, a person with Git on their own machine, or an AI agent. The owner does not publish. The owner asks for something to be published and checks the result.

## What the site is

- Address: https://worthy-words.github.io/
- Built with Hugo 0.152.2 (needs 0.146 or later; the templates use the newer template layout).
- Every push to `main` builds and publishes the site through GitHub Actions (`.github/workflows/hugo.yml`). A build takes about half a minute.
- The site is multilingual. Each language has its own folder and its own address, with the same structure in every language:

| Language | Content folder | Address | Articles section | About page |
| --- | --- | --- | --- | --- |
| English (default) | `content/en/` | `/en/` | `content/en/articles/` | `content/en/about/index.md` |
| Norwegian | `content/no/` | `/no/` | `content/no/artikler/` | `content/no/om/index.md` |
| Spanish | `content/es/` | `/es/` | `content/es/articulos/` | `content/es/acerca/index.md` |
| Russian | `content/ru/` | `/ru/` | `content/ru/stati/` | `content/ru/o-sajte/index.md` |
| Chinese (simplified) | `content/zh/` | `/zh/` | `content/zh/wenzhang/` | `content/zh/guanyu/index.md` |
| Brazilian Portuguese | `content/pt-br/` | `/pt-br/` | `content/pt-br/artigos/` | `content/pt-br/sobre/index.md` |
| Hindi | `content/hi/` | `/hi/` | `content/hi/lekh/` | `content/hi/parichay/index.md` |
| German | `content/de/` | `/de/` | `content/de/artikel/` | `content/de/ueber/index.md` |
| French | `content/fr/` | `/fr/` | `content/fr/articles/` | `content/fr/a-propos/index.md` |
| Italian | `content/it/` | `/it/` | `content/it/articoli/` | `content/it/chi-siamo/index.md` |
| Polish | `content/pl/` | `/pl/` | `content/pl/artykuly/` | `content/pl/o-nas/index.md` |
| Romanian | `content/ro/` | `/ro/` | `content/ro/articole/` | `content/ro/despre/index.md` |
| Dutch | `content/nl/` | `/nl/` | `content/nl/artikelen/` | `content/nl/over-ons/index.md` |
| Czech | `content/cs/` | `/cs/` | `content/cs/clanky/` | `content/cs/o-nas/index.md` |
| Swedish | `content/sv/` | `/sv/` | `content/sv/artiklar/` | `content/sv/om-oss/index.md` |
| Hungarian | `content/hu/` | `/hu/` | `content/hu/cikkek/` | `content/hu/rolunk/index.md` |
| Greek | `content/el/` | `/el/` | `content/el/arthra/` | `content/el/schetika/index.md` |
| Portuguese (Portugal) | `content/pt-pt/` | `/pt-pt/` | `content/pt-pt/artigos/` | `content/pt-pt/sobre/index.md` |
| Finnish | `content/fi/` | `/fi/` | `content/fi/artikkelit/` | `content/fi/tietoa/index.md` |
| Danish | `content/da/` | `/da/` | `content/da/artikler/` | `content/da/om-os/index.md` |
| Slovak | `content/sk/` | `/sk/` | `content/sk/clanky/` | `content/sk/o-nas/index.md` |
| Bulgarian | `content/bg/` | `/bg/` | `content/bg/statii/` | `content/bg/za-nas/index.md` |
| Croatian | `content/hr/` | `/hr/` | `content/hr/clanci/` | `content/hr/o-nama/index.md` |
| Lithuanian | `content/lt/` | `/lt/` | `content/lt/straipsniai/` | `content/lt/apie-mus/index.md` |
| Slovenian | `content/sl/` | `/sl/` | `content/sl/clanki/` | `content/sl/o-nas/index.md` |
| Latvian | `content/lv/` | `/lv/` | `content/lv/raksti/` | `content/lv/par-mums/index.md` |
| Estonian | `content/et/` | `/et/` | `content/et/artiklid/` | `content/et/meist/index.md` |
| Irish | `content/ga/` | `/ga/` | `content/ga/ailt/` | `content/ga/fuinn/index.md` |
| Maltese | `content/mt/` | `/mt/` | `content/mt/artikli/` | `content/mt/dwarna/index.md` |
| Tagalog | `content/fil/` | `/fil/` (key `fil`: Hugo maps the code `tl` to `fil` and then finds no `i18n/tl.toml`) | `content/fil/mga-artikulo/` | `content/fil/tungkol-sa-amin/index.md` |
| Amharic | `content/am/` | `/am/` | `content/am/tsihufoch/` | `content/am/sile-egna/index.md` |
| Swahili | `content/sw/` | `/sw/` | `content/sw/makala/` | `content/sw/kuhusu-sisi/index.md` |
| Urdu | `content/ur/` | `/ur/` (right to left: `languageDirection = "rtl"`) | `content/ur/mazamin/` | `content/ur/hamare-bare-mein/index.md` |
| Bengali | `content/bn/` | `/bn/` | `content/bn/probondho/` | `content/bn/amader-somporke/index.md` |
| Turkish | `content/tr/` | `/tr/` | `content/tr/makaleler/` | `content/tr/hakkimizda/index.md` |
| Japanese | `content/ja/` | `/ja/` | `content/ja/kiji/` | `content/ja/watashitachi-ni-tsuite/index.md` |
| Indonesian | `content/id/` | `/id/` | `content/id/artikel/` | `content/id/tentang-kami/index.md` |
| Arabic | `content/ar/` | `/ar/` (right to left: `languageDirection = "rtl"`) | `content/ar/maqalat/` | `content/ar/man-nahnu/index.md` |
| Nyanja (Chichewa) | `content/ny/` | `/ny/` | `content/ny/nkhani/` | `content/ny/za-ife/index.md` |

- The root address `/` sends readers to the default language.
- Every page has one language button in the top right (a globe and the current language). It opens a list of the languages. Each one goes to the same page in that language when a translation exists, and to that language's front page when it does not. The button is plain HTML (`<details>`), so it works without JavaScript, and it lists new languages automatically. The list shows only the languages we have: a language appears once it has at least one published article or open letter (partial `sprak-aktive.html`); the page's own language is always shown. A language without texts stays in `hugo.toml` and appears by itself when its first text is published. At the top of the list stand the most used languages (`params.mestBrukte` in `hugo.toml`, the page's own language first); below them all languages, sorted alphabetically by the Latin form of each language name (`params.latin` in `hugo.toml`), so one order covers every script; the footer list uses the same order. Our reading script adds a search box at the top of the list: it finds a language by its own name, its Latin form, its English name (`params.engelsk`) or its code, with or without accents, and Enter opens the first one found. While searching, the most-used group is hidden so each language shows once. Without the script the box stays hidden and the whole list can be scrolled. The list scrolls inside its box, which is never taller than the window. `side.css` and `lesing.js` are linked with `?v=` and a short hash of their content, so a reader's browser fetches a changed file at once instead of using an old cached copy. English is the default language: the site's root sends a new reader to `/en/`. When a reader picks a language in the language button or the footer, the reading script remembers it in that reader's own browser (localStorage `ww-sprak`, nothing is sent anywhere), and the root then sends that reader to the chosen language on the next visit. The root page is made by `layouts/alias.html`; without the script it always goes to English.
- No external code, no external fonts, no tracking. Keep it that way. The only script is our own reading script for long articles (see below); every page must still work without it.
- Every page also gets a plain-text copy, `index.txt`, linked as "Plain text" under the title. The Markdown in `content/` stays the human-readable master, so the site can be rebuilt anywhere.
- The site is only for the owner's Bible articles and open Bible letters (letters on biblical themes, in the manner of the apostles' letters). Publish nothing else here.

## Look and fixed wording (owner's rule, 19 December 2026)

All page formatting can change without touching the articles. The articles hold only their text and front matter.

- Styling: `static/css/side.css` (one file).
- Page frame: `layouts/baseof.html` (masthead and menu), `layouts/_partials/bunntekst.html` (footer), `layouts/page.html` (article head: kind, title, lead, byline, dates, version, reading time, plain-text link; contents panel; toolbar), `layouts/_partials/om-artikkelen.html` (the fixed "About this article" box), `layouts/_partials/dato.html` (dates in the page's language).
- Every fixed word on the page comes from `i18n/<lang>.toml`, so it changes with the language.
- Article front matter that the frame reads: `title`, `description`, `date`, `lastmod`, `versjon`, `translationKey`, and optionally `forfatter` (byline), `innhold: true` (contents panel and reading tools), `skrift` (scripture panel data).

### Themes (like Omarchy: one palette, one switch)

- A theme is a small file `data/tema/<name>.toml` with fonts and three palettes (`[lys]` light, `[mork]` dark, `[kontrast]` high contrast) in six roles: `bakgrunn`, `flate`, `tekst`, `dempet`, `linje`, `lenke`. `layouts/_partials/tema.html` turns it into CSS variables.
- One switch for the whole site: `params.tema` in `hugo.toml` (`pergament` now; `blekk` is a second example).
- Readers choose Automatic, Light, Dark or High contrast in the footer; without the script the device setting decides.
- Navigation on every page: Home in the menu, breadcrumbs, "To top", and "More articles" under each article.

### Adding a language

The goal is every language on earth, so adding one needs words only, no code:

1. Copy `i18n/en.toml` to `i18n/<code>.toml` and translate every value, including `months` (twelve names, comma separated) and `dateLayout` (D = day, M = month name, Y = year, e.g. `"D. M Y"`), and the `[readingTime]` forms.
2. Add a `[languages.<code>]` block to `hugo.toml` (languageCode, languageName in its own language, contentDir, weight, `beskrivelse`, `latin` and `engelsk` for the language list, and its menu names and section paths).
3. Create `content/<code>/` with `_index.md`, the articles section `_index.md` (with `cascade: kategori: "artikkel"`) and the about page.
4. Scripture panel text in that language: a public-domain Bible in that language in `data/skrift/*.json`, with links on to several Bibles in that language. Each verse entry carries `<code>` (the label), `html_<code>` (the panel text) and the file carries `kilder_<code>` (the note on sources); `layouts/page.html` picks them by the page's language and falls back to English. The keys are made outside this repository by the owner's tools (`langdata.py`).
5. Translate the articles, then publish all languages together.
6. **A translation may follow an older version** (owner's rule, 19 Dec 2026: a new major version in English and Norwegian goes out without waiting for the other languages). Each language file has its own `versjon`. A translation's version is the version it follows, plus an optional translation revision: `9.01.1` is the first corrected Spanish text of 9.01. When the default language has a newer version, the translation's page says so and links to it (`newerVersion` in `i18n/`). The panel data keeps the verses that older translations still link to. Every language is checked independently before its pull request.
For right-to-left languages set `languageDirection = "rtl"` in that language's block; the page then gets `dir="rtl"` and the layout mirrors by itself (tested). Fonts for other scripts come from the reader's own device (font stacks per script in `side.css`); no fonts are downloaded.

## BitTorrent and magnet links (owner's request, 19 December 2026)

Every article version is also shared over BitTorrent, automatically, once the owner has merged it to `main` (merging is the approval).

- The build runs `scripts/torrent.py` (open-source library [torf](https://github.com/rndusr/torf), GPL-3.0). For each article version without a torrent it makes `static/torrent/<bundle>/` (per language: the page as one self-contained `.html` that works offline, `.txt`, `.md`; plus `README.txt`), `static/torrent/<bundle>.torrent` and the magnet link in `data/torrent.json`, then commits them to `main` as github-actions[bot]. Existing bundles are never changed, so links stay valid; a new version gets a new bundle, and so does a version that gains a language (its name ends in `-3lang`, `-4lang` …) or a translation on another version (`-es9.01.1`).
- The site is the web seed (BEP 19, `url-list` = `https://worthy-words.github.io/torrent/`): a download works with no peers, and nobody seeds from their own computer, so no personal IP address joins the swarm. Add more web seeds when mirrors exist.
- The torrent holds no personal data: created by "Worthy Words", the article's own date, the site address as comment.
- "About this article" shows the torrent file and magnet link. A magnet link needs either a peer or a client that reads the `xs`/`ws` parameters; the torrent file always works.
- `python3 scripts/torrent.py --check` lists versions that still lack a bundle.

## Licence and being found (owner's decisions, 20 December 2026)

- **Licence:** the texts are published under CC BY-SA 4.0. Name and address of the licence stand only in `hugo.toml` (`params.lisens`, `params.lisensURL`); the sentence around it is in `i18n/<lang>.toml` (`license`, `licenseText`, `licenseQuotes`). It shows in the footer, in "About this article", in each `index.txt`, in the RSS feed and in each new torrent's `README.txt`. Never write it into an article.
- **Sitemap, robots.txt and RSS** are made by our own templates (`layouts/sitemap.xml`, `sitemapindex.xml`, `robots.txt`, `rss.xml`). They build full addresses from `params.adresse` with the partial `hel-adresse.html`, so the site still works from any mirror (`baseURL` stays `/`). Each language has its feed at `/<lang>/index.xml`.
- **Page metadata** (`layouts/_partials/metadata.html`): canonical address on the main site (mirrors point back to it), hreflang with full addresses plus `x-default`, Open Graph for link previews, and schema.org `Article` data (a JSON data block, not a script that runs). Never put a person's name there.
- **After each publish** the separate workflow `Varsle søkemotorer og arkiv` (`.github/workflows/varsle.yml`) runs `scripts/varsle.py`: it reads the live sitemap, sends all addresses to IndexNow (key in `params.indexnow`, key file `static/<key>.txt`) and asks the Internet Archive's Wayback Machine to save each page. No account; it can never fail or delay the publish (it has its own queue, and a newer publish cancels an older notice run).

## The rule that matters most: anonymity

The site is published under the pseudonym **Worthy Words**. Nothing public may point to the owner.

Before anything is published, check all of these:

- No personal names of the owner or his family in text, front matter, file names, commit messages or pull requests. Remove bylines and signatures such as "By …" or "— …".
- No personal email addresses or phone numbers anywhere.
- Commits must be authored with a noreply address, never a personal one. Web commits by the owning GitHub account use `353391670+vedhogger-dev@users.noreply.github.com` automatically. An AI agent's own noreply address is also fine.
- Names of other private persons only with their written consent.
- Images: strip EXIF data (location, camera, name) before adding them.
- No links from the site to accounts that carry a real name.

If you find any of these in a text, remove it. If removing it would change the meaning, stop and ask the owner.

## Two stages: prepare, then publish

1. **Prepare.** Get the text, remove names, convert it to Markdown, and translate it into every site language. Translation is part of preparing, not publishing. A text is ready only when every language version exists and has been checked.
2. **Publish.** All language versions of a text go out together, in one pull request. Never publish one language on its own.

## Preparing an article (all languages)

An article is one Markdown file per language. The language versions are linked by a shared `translationKey`.

1. **Get the newest version of the text.** The owner keeps drafts in OneDrive, Google Drive or Claude Docs. If two versions differ in content (not just formatting), ask which one to use.
2. **Do not change the wording.** Only convert the formatting (see "Markdown rules" below) and remove names.
3. **Create one file per language**, with a file name (slug) in that language:
   - `content/en/articles/<english-slug>.md`
   - `content/no/artikler/<norwegian-slug>.md`
   - Slugs are lowercase ASCII with hyphens. Write æ as `ae`, ø as `o`, å as `a`.
4. **Front matter** (the same keys in every language):

```yaml
---
title: "Why Would a Loving God Permit Evil?"
description: "A reader's answer from the biblical texts themselves"   # shown under the title
date: 2026-12-18          # publication date, YYYY-MM-DD
versjon: "1"              # raise by 1 for each published revision
translationKey: "hvorfor-tillater-gud-ondskap"   # identical in all language versions
---
```

   Optional keys: `lastmod: YYYY-MM-DD` when a published text is revised, and `aliases: ["/old/address/"]` when an address changes. Do not set `kategori`; the section sets it.
5. **Translations.** If the owner has written only one language, translate faithfully into the other. Keep the structure identical: the same headings, lists, quotes and verse references, in the same order. Bible references use that language's book names (Norwegian: «1. Mosebok», «Klagesangene», «Åpenbaringen» …). Quote from the article's own renderings, not from a copyrighted Bible edition. Hebrew and Greek stay as they are.
6. **Build and check** (see below). Then **publish all language versions together** (see the routes below).

### Markdown rules

- Section titles in capitals become `## Sentence case`; sub-sections become `###`.
- Bullet characters (`•`) become `- `.
- A quoted passage on its own becomes a block quote (`> `).
- Norwegian text uses «» for quotes and ‘’ inside them.
- A paragraph must never start with a number followed by a full stop, as in «1. Mosebok …». Markdown would turn it into a numbered list. Rephrase, for example «I 1. Mosebok …».

## Adding open letters (first time)

Letters work like articles but live in their own section. The first time:

1. Create `content/en/letters/_index.md` and `content/no/brev/_index.md`:

```yaml
---
title: "Open letters"        # Norwegian: "Åpne brev"
translationKey: "brev"
cascade:
  kategori: "brev"
---
```

2. Add a menu entry for each language in `hugo.toml` (`/letters` and `/brev`).

The front page shows letters automatically once one exists.

## Adding a language

1. Add a `[languages.xx]` block in `hugo.toml` with `languageCode`, `languageName`, `contentDir = "content/xx"`, `weight`, `params.beskrivelse`, `params.latin`, `params.engelsk` and the menus.
2. Copy `i18n/en.toml` to `i18n/xx.toml` and translate every value.
3. Create `content/xx/` with `_index.md`, the articles section `_index.md` (same `translationKey` and `cascade` as the others) and the About page.
4. Give each translated article the same `translationKey` as its originals.
5. Add a paragraph in that language to `static/404.html`.

## Build and check before publishing

```sh
hugo --gc --minify --panicOnWarning
```

Then check:

- The build has no errors or warnings.
- `grep -rliE "placeholder|plassholder|lorem" public/` finds nothing, and neither does a search for the owner's names and email.
- Every new page exists in every language, and the language button on it points to its translation.
- Look at the pages in a browser (`hugo server`, or a screenshot).

## Publishing routes

All routes end the same way: changes reach `main`, GitHub Actions builds the site, and the result is checked live. One pull request carries every language version of the text.

### A. With Git (a person, or an agent with push access)

```sh
git switch -c <short-branch-name>
# add or change files
hugo --gc --minify --panicOnWarning
git add -A && git commit -m "<what was published>"
git push -u origin <short-branch-name>
```

Open a pull request into `main`, merge it, and delete the branch. Direct pushes to `main` also work, but a pull request leaves a clear record.

### B. In a browser on github.com (a person)

1. Sign in as the account that owns the `worthy-words` organization.
2. New file: open the folder, choose **Add file → Create new file**, enter the file name, paste the content, **Commit changes**.
3. Changed file: open it, click the pencil, replace the content, **Commit changes**.
4. Deleted file: open it, **⋯ → Delete file**, **Commit changes**.
5. For several files, commit to a new branch first, then open one pull request and merge it.

### C. An AI agent without Git access (browser automation)

Follow route B through browser automation, with these differences:

- Confirm the signed-in GitHub account before anything else. If it is not the owning account, stop and tell the owner.
- Never type file contents with simulated keystrokes. The editor adds indentation and closes brackets. Instead, focus the editor, select all, and paste the exact text with a script. `AGENTS.md` has a script that does this.
- Do not click by screen coordinates near the top of github.com. The Copilot button in the header can sit where "Commit changes…" is expected. Find buttons by their text.
- File uploads through automation may be blocked. Use the editor method instead.

## After publishing

1. Wait for the **Bygg og publiser** run under Actions to turn green.
2. Open the new pages in every language and use the language button on each.
3. Report to the owner with links to every language version and one screenshot. That is the only thing the owner needs to look at.
4. If the owner wants changes, make them, raise `versjon`, set `lastmod`, and publish again.

## Long articles: contents list, scripture panel and reading tools

- `innhold: true` in the front matter adds a contents list built from the `##` headings: a fixed column on the left on wide screens, a fold-out "Contents" at the top on narrow ones.
- `skrift: "<name>"` adds a scripture panel from `data/skrift/<name>.json`. Each reference in the text is a Markdown link to `#ref-…`; clicking it shows the full passage (English and Hebrew or Greek) on the right on wide screens, or in a bottom panel on narrow ones. This uses CSS `:target` only.
- The data file is generated from the article's Markdown master by the project's build tools (`ww.py forbered`: refindex, mkdata, nordata). Each passage holds the full verses in the page's language from a public-domain Bible (English: BSB/KJV with Apocrypha; Norwegian: Bibelen 1930), the Hebrew or Greek, and "Read on" links to other translations (NWT on jw.org in the page's language, Bible Gateway, Bible Hub). Copyrighted Bibles are only linked, never copied. The texts live in our own files, so the panel works if the linked sites go offline.
- A new language needs a public-domain Bible in that language for the panel; until there is one, the panel shows English with a note. The same `#ref-…` targets are used in every language version.
- **Reading tools** (`static/js/lesing.js`, our own script, loaded only on pages with `innhold: true`): a toolbar with Contents, Scripture, Listen and text size A− / A+. The reader can turn the contents column (left) and the scripture column (right) on and off; the choice is remembered in the reader's own browser (localStorage), nothing is sent anywhere. With room for them the panels are side columns; without room the contents opens as a drawer and the scripture as a bottom panel. The contents list marks the section being read. Listen uses the browser's own voices, reads paragraph by paragraph from where the reader is, highlights the paragraph, and skips Hebrew and Greek. Without the script, the page falls back to the CSS-only behaviour above.
- `unsafe = true` in `hugo.toml` lets articles mark Hebrew and Greek with `lang` and `dir` spans. Content is written only by us.
