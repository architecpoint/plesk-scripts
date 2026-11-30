---
applyTo: '.github/workflows/*.yml,.github/workflows/*.yaml'
description: 'Repository pointers for authoring and validating GitHub Actions workflows.'
---

# Workflow changes

For CI jobs and local check commands, read
[CONTRIBUTING → Testing](../../CONTRIBUTING.md#testing) and
[CI](../../CONTRIBUTING.md#ci). For release automation, also read
[Releases](../../CONTRIBUTING.md#releases).

When authoring workflows or reviewing their security, use the
[github-actions-hardening skill](../skills/github-actions-hardening/SKILL.md)
and its relevant references for triggers, script injection, token permissions,
or action pinning. Reuse already-loaded guidance.

Keep workflow changes limited to the requested behavior. Pin each action to a
full commit SHA with a version comment, set explicit least-privilege permissions,
and validate changed files with actionlint. For run status or logs, use
`gh run --help`.
