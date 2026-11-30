---
name: gh-cli
description: 'Use gh for GitHub pull requests, issues, workflow runs, releases, and repository settings.'
---

# GitHub CLI

Use `gh` for GitHub operations. Start with the requested subcommand's installed
help (`gh pr create --help`, for example) rather than loading a full CLI manual.
Reuse this guidance if it is already loaded.

## Route by task

| Task | Read or run |
| --- | --- |
| Create a PR | Read the [PR template](../../PULL_REQUEST_TEMPLATE.md); use `gh pr create --help` |
| Inspect a PR or checks | `gh pr view --help`, `gh pr checks --help` |
| Track issues | Read the [issue tracker guide](../../../docs/agents/issue-tracker.md) |
| Triage labels | Read the [label guide](../../../docs/agents/triage-labels.md) |
| Inspect Actions runs | `gh run list --help`, `gh run view --help` |
| Change workflows | Read the [workflow pointers](../../instructions/github-actions-ci-cd-best-practices.instructions.md) |
| Releases | Read [CONTRIBUTING → Releases](../../../CONTRIBUTING.md#releases) before using `gh release` |
| Repository settings or other operations | `gh <command> --help`; `gh api --help` when no subcommand fits |

## Execution

- Use the current repository, or pass `--repo owner/name` when the target differs.
- Request only needed fields with `--json`; disable pagers with `GH_PAGER=cat`.
- For multiline PR bodies, use `--body-file` with a session artifact.
- Check authentication with `gh auth status`; keep tokens out of output.
- Perform only the requested mutations and verify their resulting state.
