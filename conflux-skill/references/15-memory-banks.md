# 15. Memory & Knowledge Systems (Discovery + Configuration) — C13 Support Chapter

**Support file for core rule C13.** Memory and knowledge setups differ per person, machine, and platform; this chapter never assumes a fixed service list.

## 15.1 Discovery procedure (once per session, at first need) [HIGH PRIORITY]

Inventory what the current session actually offers, in this order — prefer the earliest usable hit:

1. **Platform-native memory/knowledge tools** already in the toolset — memory search, knowledge-base retrieval, project wiki, user-profile/rules stores. Check these first.
2. **MCP servers that look like memory/knowledge** — scan the session's tool list or the platform's MCP config for server/tool names such as `recall`, `memory`, `search`, `query`, `graph`, `notes`, `knowledge`. Read the tool descriptions before calling.
3. **Platform-configured memory/knowledge services** — entries the user registered in the platform's MCP/memory settings. Verify reachability before relying on one mid-task.

Decision output: which system(s) will be queried for this task, or "none available" → announce per C13 (once per session).

## 15.2 Configuration method

When a service is not wired into the platform, add it through the platform's MCP/memory settings (the same server-entry pattern, with the platform's own config file/key). After editing, start a new session or restart the client — MCP servers connect at session start. Native tools then appear as `mcp__<service-name>__*`.

## 15.3 Transport, credentials, and read-only boundary [MANDATORY]

- Non-loopback services require **HTTPS with certificate verification** before credentials, session identifiers, or private queries are transmitted. A private IP, VPN, tunnel, or "internal" hostname is not automatically loopback.
- Prefer a **credential reference** (an environment-variable name, OS secret-store entry, or platform-managed credential) over storing a secret value. Resolve it inside the client process; do not put secrets in command-line arguments, URLs, shell history, reports, or process-visible environment assignments.
- Queries are read-only; never write to a memory system unless the user explicitly asks. Verify the service's identity, purpose, data scope, transport security, and read-only tool schema before sending personal content.
- Do not disable certificate checks or send real credentials to probe an insecure endpoint: fail closed and report the configuration problem.

## 15.4 Troubleshooting quick table

| Symptom | Cause / action |
|---|---|
| HTTP 401 / 403 | Token expired or wrong scope — check expiry, ask the user for a fresh credential |
| Config written but no `mcp__<name>__*` tools | MCP connects at session start — restart the client or start a new session |
| Tool returns a scope/permission error | Current credential lacks the needed scope — use a read-only alternative or request a wider scope |
| Connection timeout | Check network / any relay or proxy in front of the service before assuming config error |

## 15.5 Maintenance notes

- If the user rotates a credential, moves a service, or adds/removes one, update the platform config in the same change.
- A filled-in private copy containing real endpoints or credentials is personal configuration: never commit, distribute, or sync it into a rule vault.