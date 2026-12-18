# Worthy Words

Source code for https://worthy-words.github.io/: biblical texts, read in their own languages, published under the pseudonym Worthy Words. The site carries only the owner's Bible articles and open Bible letters.

The site is multilingual. English is at `/en/` and Norwegian at `/no/`, with the same structure in both. Every page has one language button that goes to the same page in the other language.

## Who does what

- **The owner** asks for a text to be published and checks the result. He does not publish.
- **Publishers** do every step, whether they are people or AI agents:
  - `PUBLISHING.md` is the complete procedure: adding articles and translations, anonymity checks, building, and three ways to publish.
  - `AGENTS.md` holds the extra rules and tools for AI agents. `CLAUDE.md` points Claude to it.

## Layout

| Path | Contents |
| --- | --- |
| `content/en/`, `content/no/` | One folder per language, with the same structure |
| `content/<lang>/articles/` or `artikler/` | Articles, one file per language, linked by `translationKey` |
| `content/<lang>/about/` or `om/` | About page |
| `i18n/` | Interface text per language (menus, labels, 404 text) |
| `layouts/` | The site's own templates (no theme) |
| `static/` | `speil.txt` (mirror list), `404.html` (root error page) and images |
| `hugo.toml` | Languages, menus and settings |
| `.github/workflows/hugo.yml` | Builds and publishes on every push to `main` |

## Build locally

```sh
hugo server                          # preview at http://localhost:1313/
hugo --gc --minify --panicOnWarning  # the same build GitHub Actions runs
```

Requires Hugo 0.152.2, or any version from 0.146 on.
