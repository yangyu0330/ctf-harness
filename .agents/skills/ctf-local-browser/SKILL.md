---
name: ctf-local-browser
description: Inspect user-provided local HTML fixtures and browser behavior in this CTF workspace using the pinned Playwright CLI and an isolated browser profile. Use for local UI observations and captured browser artifacts.
---

# Local browser observations

For interpreting supplied source, saved traffic, or observed state changes, read
[the web reasoning guide](../ctf-local-analysis/references/web.md). Define which
observable state would answer the question before interacting with a local UI.

The Microsoft Playwright CLI is installed only in
`ctf-harness/browser/node_modules/.bin/playwright-cli.cmd` on Windows.
Use its `--help` for current commands. It is pinned in that folder's
`package-lock.json`; it is not a global npm installation.

Read `ctf-harness/setup-status.json` for whether browser startup was verified.
The included `local.config.json` uses an isolated headless Edge profile and
allows the local fixture origin `http://127.0.0.1:8765`. It does not attach to
the user's existing browser. The configuration is a workflow setting, not an
OS network sandbox.

For a known local page, create a uniquely named session with `-s=<name>` and
use `open`, `snapshot`, `find`, `click`, `console` and `requests` as appropriate.
Read current element references from the snapshot before acting. Close only
the named session created for this analysis; never use `close-all` or `kill-all`.
The included `smoke_browser.py` serves and tests only the bundled synthetic
page; do not substitute an unreviewed script or executable into it.

Store useful observations in the problem's case with their provenance. Request
logs and browser state can contain credentials; do not automatically export
cookies, authentication state, full headers or bodies into a writeup. Prefer
the harness HAR summary when the task needs only method/path/status metadata.

This skill supports observation of supplied local material. It does not provide
remote vulnerability probing, payload iteration or an automated attack loop.

Source: https://github.com/microsoft/playwright-cli . This skill's text is local;
the upstream CLI is installed via npm with its own license and lockfile.
