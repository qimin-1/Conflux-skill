# 15. Memory Banks (hindsight + gbrain) — C15 Support Chapter

This chapter supports core rule **C15**: it holds everything needed to configure, verify, and fall back to the user's two remote memory services. **This distributed version is a TEMPLATE — every endpoint and credential below is a placeholder. Each adopter fills in their own values locally, and real credentials must never be committed to a public repo** (consistent with the sensitive-document exclusion in `10-project-archives.md`).

## 15.1 The two services

| Service | Role | URL | Auth | Notes |
|---|---|---|---|---|
| **hindsight** | Memory bank: personal facts, project history, preferences, commitments | `http://<your-memory-server>:<port>/mcp/<your-bank-id>/` | HTTP Basic — `Authorization: Basic <base64(user:password)>` | `hindsight-mcp-server`; session-based (issues `Mcp-Session-Id`); main query tool `recall` |
| **gbrain** | Knowledge brain: knowledge pages, notes, code graph, timelines, chronicle | `http://<your-knowledge-server>:<port>/mcp` | OAuth Bearer — `Authorization: Bearer <your-bearer-token>` | `gbrain`; **stateless** (no session header); main query tools `search` / `query`; tokens can carry scope and expiry — record yours in your private copy |

## 15.2 Key read-only tools (prefer these for C15 queries)

- **hindsight**: `recall` (semantic memory search — the main query tool), `list_memories` (browse facts), `get_bank` (bank profile)
- **gbrain**: `search` (full-text keyword search), `query` (hybrid vector + keyword + multi-query expansion — the main query tool), `list_pages`, `get_page`, `get_brain_identity`, `whoami`

Write tools (`retain`, `sync_retain`, `put_page`, …) exist but C15 forbids using them unless the user explicitly asks to store something.

## 15.3 Config method (when C15 finds the banks unavailable)

**ZCode** — user scope, file `~/.zcode/cli/config.json` (Windows: `C:\Users\<username>\.zcode\cli\config.json`), merge into `mcp.servers` (compatibility fallback: `~/.agents/mcp.json` with top-level `mcpServers` key):

```json
{
  "mcp": {
    "servers": {
      "hindsight": {
        "type": "streamable-http",
        "url": "http://<your-memory-server>:<port>/mcp/<your-bank-id>/",
        "headers": { "Authorization": "Basic <base64(user:password)>" },
        "disabled": false
      },
      "gbrain": {
        "type": "streamable-http",
        "url": "http://<your-knowledge-server>:<port>/mcp",
        "headers": { "Authorization": "Bearer <your-bearer-token>" },
        "disabled": false
      }
    }
  }
}
```

After editing, **restart the client / start a new session** — MCP servers connect at session start. Native tools then appear as `mcp__hindsight__*` and `mcp__gbrain__*`.

**Other platforms** (same server entries, different file/key): Claude Code → `~/.claude.json` or project `.mcp.json`, top-level `mcpServers`; CodeBuddy / Codex → their MCP config under `.codebuddy` / `.codex` equivalents. Key shape is always `"<name>": { "type": "streamable-http", "url": ..., "headers": { "Authorization": ... } }`.

## 15.4 Verification (connectivity + auth)

One-liner per service — expect HTTP 200 with a `serverInfo` JSON:

```bash
curl -s -m 15 -X POST "http://<your-memory-server>:<port>/mcp/<your-bank-id>/" \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Basic <base64(user:password)>" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"check","version":"1.0"}}}' -w "\n[HTTP %{http_code}]"
```

(Same for gbrain with its URL + Bearer header.)

## 15.5 Raw MCP-over-HTTP fallback (when native tools are not loaded mid-session)

1. `POST initialize` (body as above) with `-D headers.txt`; extract `Mcp-Session-Id` from response headers — hindsight issues one; gbrain returns none (stateless, skip the header thereafter).
2. `POST` notification `{"jsonrpc":"2.0","method":"notifications/initialized"}` → HTTP 202.
3. `POST` `{"jsonrpc":"2.0","id":2,"method":"tools/list"}` → tool inventory.
4. `POST` `{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"recall","arguments":{"query":"..."}}}` → results under `result.content[].text` (JSON string) / `result.structuredContent`.

All requests carry the same `Content-Type`, `Accept: application/json, text/event-stream`, and `Authorization` headers; responses are SSE (`event: message` + `data: {json}`) — parse the `data:` line.

## 15.6 Troubleshooting quick table

| Symptom | Cause / action |
|---|---|
| HTTP 401 / 403 | Token expired or wrong — check the token's expiry; ask the user for a fresh token |
| Config written but no `mcp__hindsight__*` tools | Normal mid-session: MCP connects at session start → restart the client |
| gbrain tool returns `insufficient_scope` | Tool needs `admin` scope; current token is read+write → use a read-only alternative, or ask the user for an admin token |
| hindsight `recall` returns `-32603 "Error handling POST request"` | Server-side bug with **Chinese query text** (reproducible on some versions; English queries on the same session work fine) → phrase recall queries in English, or mix with English keywords |
| Connection timeout | Servers are remote; check network / whether any relay or proxy in front of the services is up before assuming config error |

## 15.7 Maintenance notes

- If the user rotates a token or moves the services, update 15.1 + 15.3 in the same change, then sync per 14.4.
- This file is **not** covered by the flat rule vault (`<Desktop>\技能备份\SKILL.md` backs up SKILL.md only) — until the vault design is extended, the authoritative live copy of the credentials also lives in `~/.zcode/cli/config.json`.
