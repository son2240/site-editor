# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## 0.1.0 - 2026-12-24

The first release.

### What it is

- A local editor (standard-library Python, optional `keyring`) that opens an existing
  HTML site in the browser on `127.0.0.1`, with an English and a Korean interface in
  plain wording.
- **Home screen:** projects as cards with real screenshots; new from the example café
  site or a blank page, open a folder in place, upload a folder or zip, import a live
  site by its address (optionally exactly as a browser draws it); rename, duplicate,
  export as zip, remove from the list, delete into a recoverable trash.
- **Design:** click to select, resize with snapping handles, drag to reorder, type in
  place with a floating text toolbar, style just a few words, phone-only changes.
  Design changes are CSS rules in `site-editor.css`; text and order changes splice only
  the edited bytes of the HTML.
- **Content and code:** a form for sites with a `content.js` data file, and a code tab
  for editing HTML/CSS directly.
- **Never lose work:** autosave, undo and redo across saves, per-file version history.
- **Publish:** GitHub Pages (git), SFTP (system OpenSSH), FTP/FTPS and folders, after a
  file list and diff, a secret scan and an explicit confirmation bound to the reviewed
  change; the server copy is backed up first, the live site is checked byte for byte
  afterwards, and the last publish can be undone in one step.
- **Safety:** binds to `127.0.0.1`, checks `Host`, a fresh session token per run (URL
  token traded for an `HttpOnly`, `SameSite=Strict` cookie, plus a token header on every
  API call); passwords in the OS credential store when `keyring` is installed, otherwise
  in a `0600` file.

### Fixed (from a full review before this release)

- **SFTP:** deploys were always reported as failed (and the publish record was never
  updated) because `-mkdir` of an existing folder prints "Failure". sftp now runs in batch
  mode and success is its exit status. Backups download in one session and an unreachable
  server raises instead of counting files as new (which would have made a rollback delete
  them). SSH key passphrases work. Password sign-in works on macOS and Linux.
  Relative remote paths create their folders correctly (SFTP and FTP).
- **Secret scan:** file names with non-ASCII characters (e.g. Korean) in unpushed commits
  or modified tracked files were never scanned; git output is now read unquoted with
  `-z`. Coverage now includes Stripe, GitLab, npm, Hugging Face, SendGrid, Slack and
  Discord webhooks, AWS secret keys, Google OAuth secrets and common credential files
  (`id_ed25519`, `.npmrc`, `.netrc`, `.aws/credentials`, service-account JSON...).
- **Live check:** paths with spaces or non-ASCII names crashed the job after a successful
  upload, and only the first eight changed files were compared. Now every changed file
  is, eight at a time. GitHub Pages: no more five-minute wait when `gh` cannot see the
  build.
- **Undo last publish (git)** is refused when nothing was ever pushed (it reverted and
  published the user's own last commit).
- **Backups:** from the second publish on, a new file with the same name as a file already on
  the server replaced it without a backup, and "Undo last publish" then deleted it. Every name
  that changes is now looked up on the server and backed up first.
- **Saving:** CRLF line endings are kept (a single edit used to rewrite every line of a
  Windows file); pages in subfolders link `../site-editor.css` (design changes never
  showed on them); pages without `</head>` no longer get the link in front of the
  doctype (quirks mode), and fragments such as search-engine verification files are left
  alone; an unchanged `content.js` keeps its comments.
- **Editor:** finishing in-place text editing with Ctrl+Enter threw an error. The
  publish dialog showed "null" when there was nothing to undo, and English labels for
  changed/deleted files read "Edit"/"Delete". A new blank site is in English for English
  users. Pressing the down arrow twice moved a list item back to where it had been, because
  the wrong item was selected after the first move. Enter inside a text from the data file
  was stored as a `<div>`, which many sites drop and so glue the words together; it is now
  stored as a `<br>`.
- **Server:** unexpected errors answer with JSON instead of dropping the connection;
  POSTs to unknown paths no longer hang; a project whose folder disappeared answers
  "folder not found"; file names containing `%` open; a git folder without a remote no
  longer breaks the publish dialog. Version histories of two sites with the same folder
  name are no longer mixed.
- **macOS and Linux:** the settings screen could not be opened or saved (it ran
  PowerShell); "Show the folder" works (Finder, the Linux file manager); Edge/Chrome is
  found in `/Applications` and under more Linux names.
- **Thumbnails:** several at once all render (they shared one browser profile, so only
  one succeeded); a hung browser is stopped.
- **Import:** a start address that redirects to another host name (example.com to
  www.example.com) imports that site instead of nothing; redirects to other hosts are
  refused before any request is made; Windows device names (`con`, `aux`...) are renamed.
- **Uploads:** `site/site/index.html` layouts, damaged zip members, names with control
  characters and files named like the upload marker are handled.
- **Docs and UI:** where passwords are stored is described accurately (the OS credential
  store only when `keyring` is installed, otherwise `~/.site-editor/secrets.json`).
  Headers written into `site-editor.css` and `content.js` name the public project
  instead of a local folder.

### Security

- `~/.site-editor` is kept `0700`; `secrets.json`, `session.json` and `targets.json` are
  written atomically with `0600` permissions; `server.log` is created `0600` and no
  longer receives the session token.
- File names with line breaks are refused before publishing (they could inject extra
  sftp commands); target settings reject user and host names starting with `-`.

### Changed

- Version history moved to `~/.site-editor/history/<folder>-<hash>/`, one folder per site.
  Snapshots made by earlier builds stay in the app's `.history/` folder.
- CI runs the tests on Ubuntu and Windows with Python 3.10 (the oldest supported version)
  and 3.13, instead of 3.12 only.
