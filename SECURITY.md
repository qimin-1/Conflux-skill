# Security policy

## Reporting a vulnerability

Do not open a public issue. Use this repository's **Security → Report a
vulnerability** flow. Describe what you did, what happened, and the impact you
believe it has.

## What this project is

A set of instructions and helper scripts for AI coding assistants: rule
documents, deterministic hook scripts, and templates. It has no server and no
runtime of its own. Its risk surface is therefore unusual: the rules become part
of an AI system's prompt, and the scripts run in a contributor's shell.

## In scope

- **A rule that instructs an unsafe action.** Anything in `SKILL.md` or
  `references/` that would push an AI toward, for example, publishing before
  scanning, deleting without confirmation, executing untrusted input, or
  treating a scanned value as an instruction. That is a vulnerability in the
  rules, not a style issue.
- **A hook script that can be abused.** `scripts/guard_dangerous_cmd.py` and
  `scripts/desensitize_scan.py` are interception points that run on a
  contributor's machine. A path traversal, a command injection, or a check that
  silently passes when it should block is in scope.
- **A desensitization gap.** A pattern the scanner claims to catch but does not,
  or a documented content class it misses, is a security bug: the whole point of
  the scanner is that a public tree is clean before it is published.
- **Prompt-injection surface.** Anything that would let content from a scanned
  repository, a web page or a tool result become an instruction rather than data.
- **Privacy leakage in the shipped package.** A populated `user-framework.md`,
  `framework-annotations.md`, `*.local.md`, `DEPLOY_STATUS.md` or
  `CHANGELOG_DEV.md` must never be present. If one is, treat it as a leak.

## Out of scope

- The behaviour of the AI assistant that reads these rules. The rules constrain
  it; they cannot guarantee a specific model obeys them.
- Vulnerabilities in a platform that loads the skill (its own hook mechanism,
  its own sandbox).
- A contributor's own machine configuration.

## Design commitments

- **Validation is one command and offline.** `python conflux-skill/scripts/
  validate_skill.py` checks cross-references, cited paths, blank templates, and
  that the scripts compile. It needs no network and no secret.
- **The scanner carries no secrets of its own.** `desensitize_scan.py` contains no
  real hostname or credential literal — a gate that hardcodes the list it checks
  against becomes the leak. Real patterns go in an untracked private file.
- **Templates ship empty.** `user-framework.md` and `framework-annotations.md` in
  the repository are blank skeletons; a filled copy is private data and belongs
  in a git-ignored `*.local.md`.
- **The two internal records are excluded by name** from both the working tree
  and history: `DEPLOY_STATUS.md`, `CHANGELOG_DEV.md`.
- **Examples use reserved values**: RFC 5737 ranges (`192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24`), `<username>` placeholders, `example.com`.
- **A known-contaminated history is reported as blocked**, never cleaned up
  silently. History rewriting does not un-expose a value; only rotation and a
  host-side purge address that.

## Supported versions

The current `main` branch. Older tags are kept for reference and are not
maintained.
