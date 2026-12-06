#!/usr/bin/env python3
"""Public-exposure desensitization scanner (Chapter 10 §10.3).

Scans a repository's working tree, full Git history, commit metadata, and binary
strings for sensitive content classes WITHOUT hardcoding any personal secrets
or hostnames in this script (§10.3.3 item 8).

Usage:
    python scripts/desensitize_scan.py [--repo <path>] [--private-patterns <file>] [--skip-history] [--json]
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Dict, List, Set, Tuple

ALWAYS_FORBIDDEN_IN_HISTORY: Set[str] = {
    "DEPLOY_STATUS.md",
    "CHANGELOG_DEV.md",
    ".task-context.md",
    ".env",
}

RETIRED_OR_FORBIDDEN_IN_WORKTREE: Set[str] = ALWAYS_FORBIDDEN_IN_HISTORY | {
    "predictions-ledger.md",
    "user-model.md",
}

TEMPLATE_TRACKED_FILES: Set[str] = {
    "user-framework.md",
    "framework-annotations.md",
    "predictions-ledger.md",
    "user-model.md",
}

FORBIDDEN_SUFFIXES: Tuple[str, ...] = (
    ".local.md",
    ".local.json",
    ".private.md",
    ".private.json",
    "_对话记录.txt",
)

SECRET_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("OpenAI/API Secret Key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{24,}\b")),
    ("GitHub Personal/App Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("AWS Access Key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{20,}\b")),
    ("Private Key PEM Block", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----")),
    (
        "Credentialed Connection URL",
        re.compile(r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^/\s:@<>]+:[^/\s@<>]{3,}@[^/\s<>]+"),
    ),
]

# Detect real Windows/Linux/macOS user-home paths while allowing placeholders like <username>
SAFE_HOME_NAMES: Set[str] = {
    "<username>",
    "username",
    "yourname",
    "your-user",
    "user",
    "example",
    "public",
    "default",
    "runner",
    "ubuntu",
    "root",
}

WIN_USER_PATH_RE = re.compile(r"[A-Za-z]:\\Users\\([^\\/\s\"'`<>|*?]+)", re.IGNORECASE)
UNIX_USER_PATH_RE = re.compile(r"(?<![A-Za-z0-9_])/(?:home|Users)/([^/\s\"'`<>|*?]+)")
IPV4_RE = re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b")

# RFC 5737 / loopback / wildcard / non-routable documentation & example networks
ALLOWED_IPV4_NETS = [
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("198.51.100.0/24"),
    ipaddress.ip_network("203.0.113.0/24"),
    ipaddress.ip_network("255.255.255.255/32"),
]


def run_git(repo: pathlib.Path, args: List[str]) -> Tuple[int, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        return proc.returncode, proc.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return 1, ""


def is_allowed_ipv4(raw: str, line: str) -> bool:
    # Skip version-like strings preceded by v/version or followed by another dot
    idx = line.find(raw)
    if idx > 0 and line[idx - 1] in ("v", "V", "."):
        return True
    try:
        ip = ipaddress.ip_address(raw)
    except ValueError:
        return True
    return any(ip in net for net in ALLOWED_IPV4_NETS)


def check_template_purity(path: pathlib.Path, text: str) -> List[str]:
    issues: List[str] = []
    name = path.name
    if name == "user-framework.md":
        for line in text.splitlines():
            stripped = line.strip()
            if re.match(r"^\|\s*[SVPWTG]\d+\s*\|", stripped):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if len(cells) >= 2 and cells[1] not in ("TBD", "WHEN … → THEN …", ""):
                    issues.append(f"Populated personal framework entry in {cells[0]} (must ship empty template)")
    elif name == "framework-annotations.md":
        m = re.search(r"Annotations total \(current-generation cumulative\):\s*(\d+)", text)
        if m and int(m.group(1)) > 0:
            issues.append("Non-zero cumulative annotations counter in shipping template")
    elif name == "predictions-ledger.md":
        m = re.search(r"Total predictions:\s*(\d+)", text)
        if not m or int(m.group(1)) > 0:
            issues.append("Populated v2 predictions-ledger data detected")
    elif name == "user-model.md":
        if "EMPTY TEMPLATE" not in text.upper() and "TBD" not in text:
            issues.append("Populated v2 user-model data detected")
    return issues


def load_private_patterns(custom_path: str | None) -> List[re.Pattern[str]]:
    candidates: List[pathlib.Path] = []
    if custom_path:
        candidates.append(pathlib.Path(custom_path))
    env_path = os.environ.get("WORKING_RULES_PRIVATE_PATTERNS")
    if env_path:
        candidates.append(pathlib.Path(env_path))
    candidates.append(pathlib.Path.home() / ".working-rules-private-patterns.txt")

    compiled: List[re.Pattern[str]] = []
    for p in candidates:
        if p.is_file():
            for raw in p.read_text(encoding="utf-8", errors="replace").splitlines():
                term = raw.strip()
                if term and not term.startswith("#"):
                    compiled.append(re.compile(re.escape(term), re.IGNORECASE))
            break
    return compiled


def scan_text(
    source_label: str,
    text: str,
    private_patterns: List[re.Pattern[str]],
    findings: List[Dict[str, str]],
) -> None:
    for lineno, line in enumerate(text.splitlines(), 1):
        loc = f"{source_label}:{lineno}"
        for label, pat in SECRET_PATTERNS:
            if pat.search(line):
                findings.append({"surface": loc, "class": "credential", "detail": label})
        for m in WIN_USER_PATH_RE.finditer(line):
            uname = m.group(1).strip()
            if uname.lower() not in SAFE_HOME_NAMES and not uname.startswith("<"):
                findings.append({"surface": loc, "class": "personal-path", "detail": f"Windows user path ({uname})"})
        for m in UNIX_USER_PATH_RE.finditer(line):
            uname = m.group(1).strip()
            if uname.lower() not in SAFE_HOME_NAMES and not uname.startswith("<") and uname != "...":
                findings.append({"surface": loc, "class": "personal-path", "detail": f"Unix home path ({uname})"})
        for m in IPV4_RE.finditer(line):
            raw_ip = m.group(0)
            if not is_allowed_ipv4(raw_ip, line):
                findings.append({"surface": loc, "class": "ip-or-asset", "detail": f"Non-documentation IPv4 {raw_ip}"})
        for idx, ppat in enumerate(private_patterns, 1):
            if ppat.search(line):
                findings.append(
                    {"surface": loc, "class": "private-pattern", "detail": f"Matched private pattern #{idx}"}
                )


def extract_ascii_strings(data: bytes, min_len: int = 8) -> str:
    chars = re.findall(rb"[\x20-\x7e]{" + str(min_len).encode("ascii") + rb",}", data)
    return "\n".join(chunk.decode("ascii", errors="ignore") for chunk in chars)


def scan_working_tree(
    repo: pathlib.Path,
    private_patterns: List[re.Pattern[str]],
    findings: List[Dict[str, str]],
) -> Tuple[int, List[str]]:
    rc, out = run_git(repo, ["ls-files", "--cached", "--others", "--exclude-standard"])
    if rc == 0 and out.strip():
        rel_paths = [p for p in out.splitlines() if p.strip()]
    else:
        rel_paths = [
            str(p.relative_to(repo))
            for p in repo.rglob("*")
            if p.is_file() and ".git" not in p.parts
        ]

    binaries: List[str] = []
    scanned = 0
    for rel in rel_paths:
        fpath = repo / rel
        if not fpath.is_file():
            continue
        scanned += 1
        name = fpath.name
        if name in RETIRED_OR_FORBIDDEN_IN_WORKTREE or name.endswith(FORBIDDEN_SUFFIXES):
            findings.append(
                {"surface": rel, "class": "forbidden-file", "detail": f"Excluded internal/private file present: {name}"}
            )
        raw = fpath.read_bytes()
        if b"\x00" in raw[:8192]:
            binaries.append(rel)
            extracted = extract_ascii_strings(raw)
            scan_text(f"{rel} (binary-strings)", extracted, private_patterns, findings)
            continue
        text = raw.decode("utf-8", errors="replace")
        for issue in check_template_purity(fpath, text):
            findings.append({"surface": rel, "class": "personal-template", "detail": issue})
        scan_text(rel, text, private_patterns, findings)

    return scanned, binaries


def scan_git_history(
    repo: pathlib.Path,
    private_patterns: List[re.Pattern[str]],
    findings: List[Dict[str, str]],
) -> int:
    if not (repo / ".git").exists():
        return 0
    rc, meta = run_git(repo, ["log", "--all", "--format=%H %an <%ae> %cn <%ce> %s"])
    commits_checked = 0
    if rc == 0 and meta:
        commits_checked = len(meta.splitlines())
        scan_text("git-commit-metadata", meta, private_patterns, findings)

    rc_files, hist_files = run_git(repo, ["log", "--all", "--pretty=format:", "--name-only"])
    if rc_files == 0:
        seen_paths: Set[str] = set()
        for line in hist_files.splitlines():
            rel_hist = line.strip()
            if not rel_hist or rel_hist in seen_paths:
                continue
            seen_paths.add(rel_hist)
            fname = pathlib.PurePosixPath(rel_hist).name
            if fname in ALWAYS_FORBIDDEN_IN_HISTORY or fname.endswith(FORBIDDEN_SUFFIXES):
                findings.append(
                    {
                        "surface": f"git-history:{rel_hist}",
                        "class": "historical-forbidden-file",
                        "detail": f"Forbidden internal/private file committed in Git history: {fname}",
                    }
                )
            elif fname in TEMPLATE_TRACKED_FILES:
                rc_revs_f, revs_f = run_git(repo, ["log", "--all", "--format=%H", "--", rel_hist])
                if rc_revs_f == 0:
                    for commit_sha in [c.strip() for c in revs_f.splitlines() if c.strip()]:
                        rc_blob, blob_txt = run_git(repo, ["show", f"{commit_sha}:{rel_hist}"])
                        if rc_blob == 0 and blob_txt:
                            for issue in check_template_purity(pathlib.Path(fname), blob_txt):
                                findings.append(
                                    {
                                        "surface": f"git-history:{commit_sha[:8]}:{rel_hist}",
                                        "class": "historical-personal-data",
                                        "detail": issue,
                                    }
                                )

    rc_revs, revs = run_git(repo, ["rev-list", "--all"])
    if rc_revs == 0 and revs.strip():
        rev_list = [r.strip() for r in revs.splitlines() if r.strip()]
        for label, pat in SECRET_PATTERNS[:5]:
            rc_g, out_g = run_git(repo, ["grep", "-I", "-n", "-E", pat.pattern, *rev_list])
            if rc_g == 0 and out_g.strip():
                for hit in out_g.splitlines()[:10]:
                    findings.append({"surface": f"git-history:{hit[:80]}", "class": "historical-secret", "detail": label})
    return commits_checked


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan repository exposure surfaces per Chapter 10 §10.3.")
    parser.add_argument("--repo", default=".", help="Target repository directory (default: current directory)")
    parser.add_argument("--private-patterns", default=None, help="Untracked file of private literal strings to flag")
    parser.add_argument("--skip-history", action="store_true", help="Scan working tree only (skip Git history)")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args()

    repo = pathlib.Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"Error: repository directory not found: {repo}", file=sys.stderr)
        return 1

    private_patterns = load_private_patterns(args.private_patterns)
    findings: List[Dict[str, str]] = []
    files_scanned, binaries = scan_working_tree(repo, private_patterns, findings)
    commits_checked = 0 if args.skip_history else scan_git_history(repo, private_patterns, findings)

    status = "CLEAN" if not findings else "BLOCKED"
    report = {
        "status": status,
        "files_scanned": files_scanned,
        "commits_checked": commits_checked,
        "binaries_inventoried": binaries,
        "private_patterns_loaded": len(private_patterns),
        "findings_count": len(findings),
        "findings": findings,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("=== §10.3 Public-Exposure Desensitization & Blast-Radius Report ===")
        print(f"Status              : {status}")
        print(f"Files scanned       : {files_scanned}")
        print(f"Git commits checked : {commits_checked}")
        print(f"Binaries present    : {len(binaries)}" + (f" ({', '.join(binaries[:5])})" if binaries else ""))
        print(f"Private rules loaded: {len(private_patterns)}")
        if findings:
            print(f"\n[BLOCKED] {len(findings)} potential exposure(s) detected:")
            for item in findings[:30]:
                print(f"  - [{item['class']}] {item['surface']} -> {item['detail']}")
            if len(findings) > 30:
                print(f"  ... and {len(findings) - 30} more.")
        else:
            print("\n[PASS] Working tree and checked history passed §10.3 deterministic checks.")

    return 0 if not findings else 2


if __name__ == "__main__":
    sys.exit(main())
