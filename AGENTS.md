# Instructions for AI agents

You are working on Worthy Words, a static multilingual site published under a pseudonym. Read `PUBLISHING.md` before you change anything. It is the full procedure. This file adds the rules and tools that matter most to an agent.

## Your role

- The owner does not publish and does not want to do the steps. Do all of them yourself, then report the result: links to every language version and one screenshot.
- Ask the owner only when (a) two versions of a text differ in content and you cannot tell which one is meant, (b) removing a name would change the meaning, or (c) a step cannot be undone, such as deleting a repository.
- Answer the owner in the language he writes in (Norwegian or English).

## Hard rules

1. **Bible texts only.** Worthy Words publishes only the owner's Bible articles and open Bible letters (letters on biblical themes, in the manner of the apostles' letters). If asked to publish anything else here, do not; tell the owner.
2. **Anonymity first.** No real names of the owner or his family, no personal email or phone, anywhere: text, front matter, file names, commits, pull requests. Commit with a noreply address only. When in doubt, leave it out and say so.
3. **Do not change the owner's wording.** Convert formatting only. A translation must keep the same structure: headings, lists, quotes and verse references, in the same order.
4. **Translate while preparing, publish all languages together.** Every article exists in every site language, linked by one `translationKey`. If the owner wrote one language, you translate the others before anything is published. All language versions go out in one pull request. Never publish one language on its own.
5. **No external code, external fonts or tracking** on the site. The one exception to "no JavaScript" is our own reading script, `static/js/lesing.js` (owner's decision, 19 December 2026). It loads on every page (the reader's choice of light, dark or high contrast) and adds the reading tools on long articles. It sends nothing anywhere, keeps settings only in the reader's browser, and every page must still work without it. Do not add other scripts.
6. **Verify before you report.** The build must be clean. The live page must show the new content, and its language button must lead to the translation.
7. **Keep a human-readable plain text.** The Markdown in `content/` is the master and must stay readable by a person. Every page is also built as `index.txt` (plain text, linked as "Plain text"), a backup from which the publishing can be reproduced anywhere.
8. **Look and text are kept apart.** Articles hold only their own text and front matter. Everything that is the same from article to article (masthead, menu, byline line, dates, "About this article" box, footer, contents panel) lives in `layouts/`, `static/css/side.css` and `i18n/<lang>.toml`. Never put layout or fixed wording into an article; change the templates instead. A byline goes in front matter as `forfatter: "Claude"`, never as a line in the text (bylines naming the owner stay forbidden, rule 2).
9. **No name or address written into anything.** The site's name and address may change, and there may be many sites under many names. They stand only in `hugo.toml` (`title`, `params.adresse`, `params.kortnavn`, and optionally a `title` per language). Templates use `site.Title`; scripts read `hugo.toml`. Never type the name or address into a template, script, style or stylesheet.
10. **Colours and fonts only from the theme.** `static/css/side.css` uses only the roles `--bakgrunn --flate --tekst --dempet --linje --lenke --serif --sans`; their values are in `data/tema/<name>.toml`, chosen by `params.tema`. Use start/end (logical) CSS properties, never left/right, so right-to-left languages mirror by themselves.

## Checks you can run

```sh
hugo --gc --minify --panicOnWarning            # must be clean
grep -rliE "placeholder|plassholder|lorem" public/   # must find nothing
```

Compare the structure of two language versions. Both should have the same number of blocks and the same verse references:

```python
import re
def blocks(path):
    body = open(path, encoding="utf-8").read().split("---", 2)[2]
    return [b.split("\n")[0][:3] for b in re.split(r"\n\s*\n", body.strip()) if b.strip()]
def refs(path):
    return sorted(re.findall(r"\d+:\d+(?:–\d+)?", open(path, encoding="utf-8").read()))
```

## Choose the route: Git first, browser only as a fallback

The Claude GitHub App is installed on the `worthy-words` organization. A session that has this repository attached as a source can push directly. Then publish with Git (route A in `PUBLISHING.md`):

```sh
git switch -c <branch> && git add -A && git commit -m "<what>" && git push -u origin <branch>
gh pr create --base main --head <branch> --title "<what>" --body "<summary>"
gh pr merge <branch> --merge --delete-branch
```

Test first with `git push --dry-run origin HEAD:refs/heads/test`. If the proxy answers that the repository is not in the session's authorized set, use the browser route below. If merging is refused, merge in the browser (one click) instead.

## Publishing without Git access (browser automation on github.com)

Create a branch first (`/branches` → New branch). Then open each file in the web editor:

- New file: `https://github.com/worthy-words/worthy-words.github.io/new/<branch>/<folder>?filename=<name>`
- Change a file: `https://github.com/worthy-words/worthy-words.github.io/edit/<branch>/<path>`
- Delete a file: `https://github.com/worthy-words/worthy-words.github.io/delete/<branch>/<path>` (skip the paste step)

Focus the editor with `document.querySelector('.cm-content').focus()`, press Ctrl+A, then run this in the page. It pastes the exact text and commits it to the branch:

```js
const ATTR = "Co-Authored-By: <agent> <noreply address>";   // your attribution lines
const sleep = ms => new Promise(r => setTimeout(r, ms));
function setVal(el, v) {
  const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, v);
  el.dispatchEvent(new Event('input', {bubbles: true}));
}
const text = "<the whole file as a JSON string>";
const editor = document.querySelector('.cm-content');
const data = new DataTransfer(); data.setData('text/plain', text);
editor.dispatchEvent(new ClipboardEvent('paste', {clipboardData: data, bubbles: true, cancelable: true}));
await sleep(600);
[...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Commit changes...').click();
await sleep(4500);   // let GitHub's suggested message finish before replacing it
const dialog = document.querySelector('[role=dialog]');
setVal(dialog.querySelector('input[type=text], input:not([type])'), "<commit message>");
setVal(dialog.querySelector('textarea'), ATTR);
await sleep(300);
[...dialog.querySelectorAll('button')].find(b => b.textContent.trim() === 'Commit changes').click();
```

Then:

1. Check that each file on the branch matches your local copy byte for byte: `git fetch`, then `cmp`.
2. Open a pull request with `https://github.com/worthy-words/worthy-words.github.io/compare/main...<branch>?expand=1&title=…&body=…`.
3. Merge it, and delete the branch.
4. Wait for the green **Bygg og publiser** run, then check the live pages.

Things that went wrong before:

- Typing text with simulated keystrokes changes it.
- Clicking by coordinates near the header opened Copilot instead of the commit dialog.
- File upload through browser automation was refused.
- `raw/refs/heads/main/<path>` can serve an older, cached file for several minutes after a commit. When a script reads a file from the repository, fetch it by commit id (`raw/<commit-sha>/<path>`) and compare a SHA-256 with your local copy before pasting.
- On the compare page, the first "Create pull request" button only opens the form. Click the submit button with the same text after it.
- Some settings pages (installed apps, deleting a repository) ask for the owner's passkey. Stop there and leave that step to the owner.
