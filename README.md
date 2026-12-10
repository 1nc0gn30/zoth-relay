<p align="center">
  <img src="assets/hero-banner.svg" alt="zoth-relay — Sandboxed Multi-Agent HTTP & MCP Relay Daemon" width="100%" />
</p>

# zoth-relay

Sandboxed multi-agent HTTP, NDJSON streaming, and MCP relay daemon on port 8765 for Linux workstations.

## What It Does

- **Multi-Protocol Agent Relay**: Exposes Streamable HTTP (`/mcp`) and stdio MCP, OpenAPI 3.1 (`/openapi-actions.json`) for Custom GPT Actions, REST `/v1` + NDJSON streaming (`/v1/exec`), and a Tailscale mobile profile (`:8766`, `/v1/ask`) on top of `127.0.0.1:8765`.
- **SHA-256 Token Registry**: Authenticates multiple AI clients (Claude Code, Cursor, Hermes, custom bots, and mobile clients) via hot-reloaded SHA-256 hashed bearer tokens in `/etc/zoth-relay/agents.yaml`.
- **Kernel & Filesystem Confinement**: Enforces realpath symlink-aware directory confinement, Landlock kernel filesystem and port sandboxing (`dev` profile), and systemd service hardening (`NoNewPrivileges`, `ProtectSystem=strict`).
- **Per-Agent Profiles & Rate Limits**: Supports `read-only`, `workspace`, `exec`, `dev`, and `mobile` capability profiles managed via `zoth-relay agent add`.
- **Append-Only Audit Logging**: Writes structured JSON audit records for every action to `/var/log/zoth-relay/audit.log`.

## Tech Stack & Structure

- **Backend**: Python FastAPI + ASGI `MCPGuard` relay daemon (`127.0.0.1:8765`)
- **Desktop & TUI**: `bin/zoth-relay-tui`, `electron/main.cjs`, `desktop/zoth-relay.desktop`
- **Static Docs/Assets**: `netlify.toml` (`publish = "public"`)

| Path | Role |
| :--- | :--- |
| `install.sh` | System service installer creating `zoth-relay` user, `/etc/zoth-relay/`, and `zoth-relay.service` |
| `config.yaml.example` | Main relay daemon configuration template (`127.0.0.1:8765`) |
| `config.mobile.yaml.example` | Tailscale mobile relay configuration template (`:8766`) |
| `agents.yaml.example` | Agent token and workspace profile registry example |
| `docs/` | Client integration guides (`claude-cursor-mcp.md`, `chatgpt-gpt-actions.md`, `generic-agent.md`, `grok-bot.md`, `muse-code.md`) |
| `GUIDE.md`, `MOBILE.md` | Operator setup and mobile companion documentation |
| `bin/zoth-relay-tui` | Terminal interface launcher |
| `electron/main.cjs` | Electron desktop shell |

## Quickstart

### System Service Installation (ZothOS / Debian / Parrot)

```bash
git clone https://github.com/1nc0gn30/zoth-relay.git
cd zoth-relay
sudo ./install.sh --with-cloudflared
sudo zoth-relay agent add hermes --profile dev
```

### Local Development & Test Suite

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
./scripts/smoke.sh
```

---

Engineered by Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) • [NullAI Platform](https://nullai.tech)
