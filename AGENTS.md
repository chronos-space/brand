# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Cursor, Copilot,
Gemini and others) and for the people working with them in this repo.

<!-- chronos:org-rules:start (managed by chronos-space/.github: don't edit inside this block) -->
## Org rules (Chronos Space)

Claude Code loads the full rules automatically when a session starts. Other
agents: run this first, and follow what it prints:

```bash
bash "${XDG_CONFIG_HOME:-$HOME/.config}/git/chronos-guardrails/agent/session-start.sh"
```

The rules are also online:
https://github.com/chronos-space/.github/blob/main/guardrails/agent/RULES.md

The essentials:

1. **Never commit or push to `main`.** Work on a branch and open a pull request.
2. **Never get around the guards:** no `--no-verify`, no `CHRONOS_*`
   overrides, no `gh pr merge --admin`, and no edits to the guard workflows.
   If a guard blocks you, fix the cause or ask the human.
3. **No secrets** in code, commits, issues or pull requests.
4. **Fill in every section of the pull request template**, and tick or remove
   every checklist item. The `approval` check stays yellow until you do.
5. **File the bugs and future work you notice as GitHub issues**, labelled
   `type: ...` and `source: agent`, not as TODO comments.
6. **Run this repo's checks before you push** (see Commands below), and keep
   this file accurate when you change the project.
<!-- chronos:org-rules:end -->

## This project

<!--
Fill in this section when the project is set up, and keep it current. An
agent setting up the repo should write it. Delete these comments once done.
-->

**What it is:** one or two sentences.

**Stack:** language, framework, database, hosting.

### Commands

| What | Command |
|---|---|
| Install | |
| Run locally | |
| Format and lint | |
| Test | |
| **Everything CI runs (run before every push)** | |

### Structure

```
folder/   what lives here
```

### Conventions

- Anything an agent should know that isn't obvious from the code: naming,
  patterns to follow, things not to touch.

- CodeRabbit, an AI reviewer, comments on ready pull requests
  (`.coderabbit.yaml`). Address its comments: fix what's right, and reply
  with the reason when you disagree. It never counts as an approval.

### Setting up a new project (for the agent doing it)

While this repo is new, set it up in separate, small pull requests:

1. The project skeleton for the chosen stack, in its standard layout.
2. Formatting and linting, with one command that checks both.
3. Tests, and **one command that runs everything CI runs** (for example
   `npm run check` or `make check`).
4. A CI workflow (`.github/workflows/ci.yml`) that runs that command on pull
   requests and on pushes to `main` only, on `ubuntu-latest`, with
   `concurrency` (`cancel-in-progress: true`), `paths` filters and a
   `timeout-minutes`. Actions minutes are shared and limited: see "Keep CI
   cheap" in the org rules.
5. `.github/dependabot.yml` for the stack's package ecosystems and
   `github-actions`, labelled `type: dependencies`.
6. `.env.example`, if the project needs configuration.
7. The "This project" section above, and the README.
