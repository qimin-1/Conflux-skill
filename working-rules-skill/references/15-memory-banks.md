# 15. Memory & Knowledge Systems (Discovery + Registry) — C15 Support Chapter

This chapter supports core rule **C15**. Memory and knowledge setups differ per person, per machine, and per platform, so this chapter defines a **generic discovery procedure** plus a **personal-services registry template** — it never assumes any specific service exists. (Generalized 2026-09-09; the old chapter hardcoded two specific personal services — the rows below are generic examples of registry entries.)

**This distributed version is a TEMPLATE — every endpoint and credential below is a placeholder. Each adopter fills in their own values locally, and real credentials must never be committed to a public repo** (consistent with the sensitive-document exclusion in `10-project-archives.md`).

## 15.1 Discovery procedure (run once per session, at first need) [HIGH PRIORITY]

Inventory what the CURRENT session actually offers, in this order — prefer the earliest usable hit:

1. **Platform-native memory/knowledge tools** already in the toolset — memory search, knowledge-base retrieval, project wiki, user-profile/rules stores. Zero setup, already loaded, usually already indexed for this user → always check first.
2. **MCP servers that look like memory/knowledge** — scan the session's tool list (or the platform's MCP config file) for server/tool names such as `recall`, `memory`, `search`, `query`, `graph`, `notes`, `knowledge`. Read the tool descriptions before calling — never guess parameters.
3. **The personal-services registry (15.2)** — services the user runs remotely. If filled in, treat entries as authoritative candidates; verify reachability (15.4) before relying on one mid-task.

Decision output: which system(s) will be queried for this task, or "none available" → announce per C15 (once per session).

## 15.2 Personal-services registry (TEMPLATE — fill in your own)

One row per remote service the user personally runs. The two rows below are **worked examples of the shape** — replace them with your own services, or delete them if you have none.

| Name | Role | URL | Auth | Main query tools | Notes |
|---|---|---|---|---|---|
| *(example)* memory-bank | Memory bank: personal facts, project history, preferences, commitments | `http://<your-memory-server>:<port>/mcp/<your-bank-id>/` | HTTP Basic — `Authorization: Basic <base64(user:password)>` | `recall` (semantic search), `list_memories`, `get_bank` | Session-based (issues `Mcp-Session-Id`) |
| *(example)* knowledge-brain | Knowledge brain: knowledge pages, notes, code graph, timelines | `http://<your-knowledge-server>:<port>/mcp` | OAuth Bearer — `Authorization: Bearer <your-bearer-token>` | `search` (full-text), `query` (hybrid vector+keyword), `list_pages`, `get_page` | **Stateless** (no session header); tokens may carry scope and expiry |

Write tools (`retain`, `put_page`, …) may exist on your services, but C15 forbids using them unless the user explicitly asks to store something.

## 15.3 Config method (when a registered service is not wired into the platform)

Generic MCP entry shape — same server entries, different file/key per platform:

```json
{
  "mcpServers": {
    "<service-name>": {
      "type": "streamable-http",
      "url": "http://<your-server>:<port>/mcp/...",
      "headers": { "Authorization": "<Basic ...  or  Bearer ...>" },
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

One-liner per service — expect HTTP 200 with a `serverInfo` JSON:

```bash
curl -s -m 15 -X POST "<service-url>" \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -H "Authorization: <your auth header>" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"check","version":"1.0"}}}' -w "\n[HTTP %{http_code}]"
```

## 15.5 Raw MCP-over-HTTP fallback (when native tools are not loaded mid-session)

1. `POST initialize` (body as above) with `-D headers.txt`; if the response headers contain `Mcp-Session-Id`, carry it on every later request — stateless servers return none (skip the header thereafter).
2. `POST` notification `{"jsonrpc":"2.0","method":"notifications/initialized"}` → HTTP 202.
3. `POST` `{"jsonrpc":"2.0","id":2,"method":"tools/list"}` → tool inventory (this replaces guessing tool names).
4. `POST` `{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"<query-tool>","arguments":{"query":"..."}}}` → results under `result.content[].text` (JSON string) / `result.structuredContent`.

All requests carry the same `Content-Type`, `Accept: application/json, text/event-stream`, and `Authorization` headers; responses are SSE (`event: message` + `data: {json}`) — parse the `data:` line.

## 15.6 Troubleshooting quick table

| Symptom | Cause / action |
|---|---|
| HTTP 401 / 403 | Token expired or wrong — check the token's expiry; ask the user for a fresh token |
| Config written but no `mcp__<name>__*` tools | Normal mid-session: MCP connects at session start → restart the client |
| Tool returns a scope/permission error | Current token lacks the needed scope → use a read-only alternative tool, or ask the user for a wider-scope token |
| Query tool errors on non-English query text | Some servers mishandle non-ASCII queries → retry the same query in English or mixed with English keywords |
| Connection timeout | Servers are remote; check network / any relay or proxy in front of the services before assuming config error |

## 15.7 Maintenance notes

- If the user rotates a token, moves a service, or adds/removes one, update the registry (15.2) + config (15.3) in the same change, then sync per 14.4.
- This file **is** covered by the package-mirror rule vault (14.4 backs up `SKILL.md` + the whole `references/` tree) — your filled-in private copy is vaulted together with the rest of the package. The working credentials additionally live in the platform MCP config, which remains the authoritative copy for actual connectivity.
