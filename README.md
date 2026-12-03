# Project name

One or two sentences on what this project does, and who it's for.

## Getting started

<!-- Requirements, then the commands to install, run and test the project. -->

```bash
# install
# run locally
# run everything CI runs, before every push
```

## How we work

This project follows the [Chronos Space contributing guide](https://github.com/chronos-space/.github/blob/main/CONTRIBUTING.md):

- **`main` only changes through approved pull requests.** Work on a branch and open a pull request. Fill in the template, then wait for another reviewer to approve it: the `approval` check turns green. Direct pushes to `main`, and pull requests merged before they're ready, are undone automatically by the `main-guard` workflow.
- **No secrets in the code.** Every push is scanned by the `secret-scan` workflow. Keep keys in environment variables or an ignored `.env` file.
- **Track work in issues.** Bugs, ideas and follow-ups go in GitHub issues with `type: ...` labels, not in TODO comments.
- **Set up your laptop once.** The git hooks catch mistakes before anything leaves your laptop, and update themselves. See [Set up your laptop](https://github.com/chronos-space/.github/blob/main/CONTRIBUTING.md#set-up-your-laptop-once).
- **AI agents** follow [`AGENTS.md`](AGENTS.md). Claude Code also loads the org's rules and guard hooks through `.claude/settings.json`.
- **Decisions** worth remembering are recorded in [`docs/adr/`](docs/adr).
- **The guard workflows are shared.** The files in `.github/workflows/` named `main-guard`, `pr-approval` and `secret-scan` only call the org's shared workflows in [chronos-space/.github](https://github.com/chronos-space/.github), so they stay up to date on their own. Don't edit or delete them.

## Releasing

Releases use [semantic versions](https://semver.org). Release notes are written from the merged pull requests and grouped by their `type: ...` labels:

```bash
gh release create v1.2.0 --generate-notes
```
