<h1 align="center">Site Editor</h1>

<p align="center">
  <b>Change your website by clicking on it. See exactly what changed. Publish it safely.</b><br>
  A local editor for existing HTML sites, made for people who have never written HTML.
</p>

<p align="center">
  <a href="https://github.com/son2240/site-editor/actions/workflows/test.yml"><img alt="tests" src="https://github.com/son2240/site-editor/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="dependencies: standard library only" src="https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f">
  <img alt="Windows, macOS, Linux" src="https://img.shields.io/badge/runs%20on-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-555">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p align="center"><b>English</b> · <a href="README.ko.md">한국어</a></p>

![The editor with the example café site: the title is selected, with resize handles and a small toolbar on the page and its settings on the left](docs/img/en-design.jpg)

## What it does

- **Click to edit.** Select any part of a page, drag the handles to resize it (it snaps to half, full and other handy widths), drag blocks to reorder them, and double-click text to type in place with a floating toolbar for font, size, bold, color and alignment.
- **Keeps your files yours.** Design changes become CSS rules in one file, `site-editor.css`, so your own stylesheets are never rewritten. Text and order changes touch only those bytes of the HTML; comments, formatting and line endings stay as they were.
- **Never loses work.** Autosave, undo and redo that keep working across saves, and a version history for every file.
- **Starts from anything.** The example site, a blank page, a folder on your computer, an uploaded folder or zip, or a live website copied from its address.
- **Publishes safely.** GitHub Pages, SFTP, FTP/FTPS or a folder, always after a file list, a diff, a secret scan and an explicit "Yes, put these changes online", with a backup, a live check and one-step undo.
- **Plain words, two languages.** An English or Korean interface with everyday wording: "Publish", "See changes", "Just this one / All similar", and sizes in "× normal text size" instead of CSS units.

## Screenshots

**Type in place.** Select a few words to style just those; everything else comes from the panel on the left.

![Editing the intro paragraph in place, with a few words selected and the floating text toolbar above them](docs/img/en-text.jpg)

**Every project at a glance,** with a real screenshot of each site. Projects are folders: open one where it is, or keep copies in the editor's own storage folder.

![The home screen: buttons to start a new site, import one or open a folder, and three recent projects with thumbnails](docs/img/en-home.jpg)

## Install and quick start

You need **Python 3.10 or newer** and nothing else; the editor uses only the standard library. Optional extras:
**git** (to publish to GitHub Pages), the **OpenSSH client** (for SFTP; built into Windows 10+, macOS and most Linux systems),
**Edge or Chrome** (project thumbnails, and importing sites that are drawn by JavaScript), and
[`keyring`](https://pypi.org/project/keyring/) (to keep server passwords in the operating system's credential store).

```bash
git clone https://github.com/son2240/site-editor.git
cd site-editor
```

| | |
|---|---|
| **Windows** | Double-click **`install.cmd`** once. It adds desktop and Start menu shortcuts and opens the editor; after that, one click on a shortcut opens it (or brings the open window to the front). No console window appears. Without the shortcuts: `py launcher.py`. |
| **macOS** | `python3 launcher.py` opens the editor in an Edge or Chrome app window, or in your default browser. |
| **Linux** | `python3 launcher.py`, the same way. |

Switch the interface language with the **한국어 / English** button at the top right.

To open one site folder directly, run `python3 editor.py --site path/to/your-site` (on Windows you can also drag the folder onto `start.cmd`). The folder joins the home screen and opens in the editor; with `--no-browser` the command only prints the local address, which carries a key that changes on every run: `http://127.0.0.1:8770/p/1a2b3c4d5e/?t=…`.

**First five minutes:** on the home screen click **New → Example site**, then

1. click the big title and drag the right handle to make it narrower;
2. double-click the title and type; select a word and press **A+**;
3. drag a menu card in front of another one;
4. press **↶** to undo, and **See changes** to see the code difference;
5. click **Publish…** and add a place to publish, for example a GitHub Pages repository or an SFTP server.

## How publishing stays safe

![The publish dialog: the target, the two changed files, a colored diff, a note and the "Yes, put these changes online" checkbox](docs/img/en-publish.jpg)

Nothing goes online until you have seen it, and every step can be undone:

1. **Review.** The dialog lists every file that will change and shows the difference against what is online: the pushed branch for GitHub Pages, or, for SFTP, FTP and folders, a record of exactly what the editor uploaded last time.
2. **Secret scan.** Files that look like passwords or keys (API tokens, private keys, `.env`, credential files) block the publish. Their values are never displayed.
3. **Explicit confirmation, bound to what you saw.** The "Yes" belongs to that exact set of changes. If any file changes after you reviewed it, the editor refuses to publish and asks you to look again.
4. **Backup first.** Before anything is replaced on an SFTP/FTP server or in a folder, the copies currently there are downloaded and kept on your computer. GitHub Pages keeps its own history.
5. **Upload.** git commit and push; SFTP through the system's OpenSSH client; FTPS with the file transfers encrypted, not only the login.
6. **Live check.** The editor fetches the published files from the site's address and compares them byte for byte, and, for GitHub Pages, waits for the Pages build when the GitHub CLI (`gh`) is signed in.
7. **One-step undo.** **Undo last publish** puts the backed-up files back (or, on GitHub Pages, pushes a commit that reverts the last one).

## Security model

- **Local only.** The server listens on `127.0.0.1` and accepts only requests whose `Host` is `127.0.0.1` or `localhost` on its port, so other machines and DNS-rebinding pages cannot reach it.
- **A new key every run.** The launcher opens an address that carries the key and trades it for an `HttpOnly`, `SameSite=Strict` cookie, and every API call must also carry the key in a header, so other websites cannot drive the editor from your browser.
- **Where passwords go.** If `keyring` is installed, server passwords and SSH key passphrases go to the operating system's credential store (Windows Credential Manager, macOS Keychain, Secret Service on Linux). Otherwise they are kept in `~/.site-editor/secrets.json`, created with `0600` permissions inside a `0700` folder. They are never sent back to the browser, logged or written into a site, and they reach OpenSSH through `SSH_ASKPASS`, never on a command line. The settings screen shows which of the two is in use.
- **Your tool folder.** `~/.site-editor` holds the session key, publish settings, server backups and the version history, and is readable by your user only.
- **Imports and uploads.** Importing a site follows links and redirects only within that site, with limits on pages, file sizes and total size. Uploaded folders and zips cannot write outside their project folder (zip-slip), and are capped at 200 MB.
- **Trust the sites you open.** A site's own JavaScript runs inside the editor's preview, in the editor's origin. Edit your own sites, or sites whose scripts you trust. (Home-screen thumbnails are rendered in a sandbox.)
- **SFTP host keys** are remembered on the first connection and checked on every one after (`StrictHostKeyChecking=accept-new`).

## Project layout

```mermaid
flowchart LR
  A[Editor window<br/>home · design · content · code] -- token-protected API --> S[Local server<br/>127.0.0.1]
  S -- instrumented page --> F[Your page in an iframe<br/>+ bridge.js handles]
  F -- resize / drag / typing --> A
  S -- CSS rules --> C[site-editor.css]
  S -- exact byte splices --> H[your HTML / content.js]
  S -- review → confirm → backup → upload → verify --> P[(GitHub Pages · SFTP · FTP · folder)]
```

| File | Role |
|---|---|
| `editor.py` | The local app server: home screen, projects, design preview, autosave, publish jobs |
| `htmlmap.py` | Maps every element to its exact place in the source, so edits never reformat your HTML |
| `static/bridge.js` | Selection, resize handles with snapping and guides, drag to reorder, in-place text editing (in a shadow DOM, so it never leaks into the site) |
| `styles.py` | Design changes as validated CSS rules, with warnings for sizes that break small screens |
| `jsdata.py` | Reads and writes a site's `content.js` data file for the Content tab |
| `importer.py`, `cdp.py` | Import a live site: crawl the same site, download its files, make links relative; a headless-browser mode for JavaScript-drawn pages |
| `targets.py`, `deploy.py` | Publish targets, review and diff, secret scan, server backup, rollback, live check |
| `credstore.py`, `askpass.py` | Where passwords are kept, and how OpenSSH asks for them |
| `projects.py`, `thumbs.py`, `launcher.py` | Project list, uploads, example sites, thumbnails, shortcuts, one server per user |
| `static/home.html`, `static/editor.html`, `static/i18n.js` | The interface, in plain Korean and English (a test fails if any text is untranslated) |
| `examples/` | The example café site in English and Korean |
| `tests/` | The test suite (below) |

## Running the tests

```bash
python3 -m unittest discover -s tests -v      # or: python3 -m pytest -q
```

The 110 tests run offline in about ten seconds, against fake sites, a fake FTP server and a local bare git remote, and CI runs them on Ubuntu and Windows with Python 3.10 and 3.13. They cover byte-exact HTML editing and line endings, CSS validation, undo across saves, imports (link rewriting, redirects, page limits), uploads (zip-slip, broken zips), every publish target (backup, rollback, secret blocking, SFTP batch commands), the token, cookie and host checks, the launcher, and translation coverage. Three of them drive Edge or Chrome (the in-page editor, thumbnails, importing a JavaScript-drawn page) and are skipped when neither is installed.

See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

## License

[MIT](LICENSE). The example sites in `examples/` use made-up content and pictures drawn for this project.
