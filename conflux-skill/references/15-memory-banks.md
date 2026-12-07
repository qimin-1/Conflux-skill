# 15. Memory & Knowledge Systems (Discovery + Registry) — C15 Support Chapter

This chapter supports core rule **C15**. Memory and knowledge setups differ per person, per machine, and per platform, so this chapter defines a **generic discovery procedure** plus a **personal-services registry template** — it never assumes any specific service exists. (Generalized 2026-09-09; the old chapter hardcoded two specific personal services — the rows below are generic examples of registry entries.)

**This distributed version is a TEMPLATE — every endpoint and credential below is a placeholder. Each adopter fills in their own values locally; real credentials must never be committed, distributed, or copied into the rule vault** (consistent with the sensitive-document exclusion in `10-project-archives.md`). Prefer a **credential reference** (the name of an environment variable, OS secret-store entry, or platform-managed credential) over a secret value in this registry. A private derivative containing real secrets inherits the same exclusion as private framework data.

**Transport boundary [MANDATORY]**: non-loopback services require **HTTPS with certificate verification** before credentials, session identifiers, or private queries are transmitted. Plain HTTP is permitted only for an explicitly verified loopback listener on the same machine; a private IP, VPN, tunnel, or "internal" hostname is not automatically loopback. Do not disable certificate checks or send real credentials to probe an insecure endpoint: fail closed and report the configuration problem.

## 15.1 Discovery procedure (run once per session, at first need) [HIGH PRIORITY]

Inventory what the CURRENT session actually offers, in this order — prefer the earliest usable hit:

1. **Platform-native memory/knowledge tools** already in the toolset — memory search, knowledge-base retrieval, project wiki, user-profile/rules stores. Zero setup, already loaded, usually already indexed for this user → always check first.
2. **MCP servers that look like memory/knowledge** — scan the session's tool list (or the platform's MCP config file) for server/tool names such as `recall`, `memory`, `search`, `query`, `graph`, `notes`, `knowledge`. Read the tool descriptions before calling — never guess parameters.
3. **The personal-services registry (15.2)** — check `references/15-memory-banks.local.md` first (git-ignored private registry if present), falling back to §15.2 below. If filled in with non-placeholder entries, treat them as authoritative candidates; verify reachability (15.4) before relying on one mid-task.

Decision output: which system(s) will be queried for this task, or "none available" → announce per C15 (once per session).

## 15.2 Personal-services registry (TEMPLATE — fill in your own)

One row per remote service the user personally runs. The two rows below are **worked examples of the shape** — replace them with your own services, or delete them if you have none.

| Name | Role | URL | Auth | Main query tools | Notes |
|---|---|---|---|---|---|
| *(example)* memory-bank | Memory bank: personal facts, project history, preferences, commitments | `https://<your-memory-server>:<port>/mcp/<your-bank-id>/` | HTTP Basic — credential reference such as `env:MEMORY_BANK_AUTH`, resolved into `Authorization: Basic <base64(user:password)>` at runtime | `recall` (semantic search), `list_memories`, `get_bank` | Session-based (issues `Mcp-Session-Id`) |
| *(example)* knowledge-brain | Knowledge brain: knowledge pages, notes, code graph, timelines | `https://<your-knowledge-server>:<port>/mcp` | OAuth Bearer — credential reference such as `env:KNOWLEDGE_BRAIN_TOKEN`, resolved into `Authorization: Bearer <your-bearer-token>` at runtime | `search` (full-text), `query` (hybrid vector+keyword), `list_pages`, `get_page` | **Stateless** (no session header); tokens may carry scope and expiry |

Write tools (`retain`, `put_page`, …) may exist on your services, but C15 forbids using them unless the user explicitly asks to store something.

## 15.3 Config method (when a registered service is not wired into the platform)

Generic MCP entry shape — same server entries, different file/key per platform:

```json
{
  "mcpServers": {
    "<service-name>": {
      "type": "streamable-http",
      "url": "https://<your-server>:<port>/mcp/...",
      "headers": { "Authorization": "<resolved from the configured credential reference at runtime>" },
      "disabled": false
    }
  }
}
```

Known per-platform locations (verify against the platform's current docs — these move):

- **ZCode** — `~/.zcode/cli/config.json` (Windows: `C:\Users\<username>\.zcode\cli\config.json`), key `mcp.servers`; compatibility fallback `~/.agents/mcp.json` with top-level `mcpServers`
- **Claude Code** — `~/.claude.json` or project `.mcp.json`, top-level `mcpServers`
- **CodeBuddy / Codex / Qoder etc.** — their MCP config under `.codebuddy` / `.codex` / vendor AppData equivalents
- **Unknown platform** — search its docs for "MCP config" rather than guessing a path

After editing, **restart the client / start a new session** — MCP servers connect at session start. Native tools then appear as `mcp__<service-name>__*`.

## 15.4 Verification (connectivity + auth)

After confirming the HTTPS/loopback boundary, run one connectivity check per service. Resolve the credential reference inside the client process and construct the authorization header **in memory**; do not expand it into a command-line argument, URL, shell history, report, or process-list-visible environment assignment. Prefer a native MCP client. If a raw `curl` check is necessary, supply a generated request configuration through protected standard input (`curl --config -`), never a persistent credential-bearing header/config file; the secret must not appear in argv or diagnostic output. Restrict and securely clean any response/header dump that may contain a session identifier or credential. A successful response may be JSON or SSE: parse the protocol message and require a valid `result.serverInfo` plus the negotiated protocol/session requirements, not merely HTTP 200.

The initialize request body is:

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"check","version":"1.0"}}}
```

Send `Content-Type: application/json` and `Accept: application/json, text/event-stream`; construct the `Authorization` value from the configured credential reference inside the client process. An environment variable name is a **credential reference**, not a stored secret, but expanding it into `curl -H ...` is still forbidden. A tool being discoverable is not proof that private queries may be sent: separately confirm service identity, data scope, intended recipient, transport, and the user's current task before including personal content.

## 15.5 Raw MCP-over-HTTP fallback (when native tools are not loaded mid-session)

1. `POST initialize` (body as above) using the in-memory/protected-stdin authentication method in §15.4; capture response headers without exposing session identifiers in logs or reports. If they contain `Mcp-Session-Id`, carry it on every later request through the same protected mechanism — stateless servers return none (skip the header thereafter).
2. `POST` notification `{"jsonrpc":"2.0","method":"notifications/initialized"}` → HTTP 202.
3. `POST` `{"jsonrpc":"2.0","id":2,"method":"tools/list"}` → tool inventory (this replaces guessing tool names). Read the selected tool's actual **input schema** and description, confirm that it is read-only and appropriate for the data being queried, then construct arguments from that schema.
4. `POST` `{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"<query-tool>","arguments":{...}}}` → results under `result.content[].text` (JSON string) / `result.structuredContent`; do not assume every tool accepts a `query` field.

All requests carry the same `Content-Type`, `Accept: application/json, text/event-stream`, and `Authorization` headers; responses are SSE (`event: message` + `data: {json}`) — parse the `data:` line.

## 15.6 Troubleshooting quick table

| Symptom | Cause / action |
|---|---|
| HTTP 401 / 403 | Token expired or wrong — check the token's expiry; ask the user for a fresh token |
| Config written but no `mcp__<name>__*` tools | Normal mid-session: MCP connects at session start → restart the client |
| Tool returns a scope/permission error | Current token lacks the needed scope → use a read-only alternative tool, or ask the user for a wider-scope token |
| Query tool errors on non-English query text | Read the actual error and server capabilities first; a controlled retry with equivalent English keywords may diagnose the path, but does not by itself prove a general encoding defect |
| Connection timeout | Servers are remote; check network / any relay or proxy in front of the services before assuming config error |

## 15.7 Maintenance notes

- If the user rotates a token, moves a service, or adds/removes one, update the registry (15.2) + config (15.3) in the same change, then sync per 14.4.
- The generic template in this file is covered by the package-mirror rule vault (14.4 backs up `SKILL.md` + the allowlisted rule tree). A filled-in derivative containing real secrets or personal endpoints is a private configuration derivative and is excluded from vault, commits, and distribution by content class. Prefer credential references so the registry itself remains non-secret; the platform MCP config or approved secret store remains authoritative for actual credentials.
