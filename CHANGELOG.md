# Changelog

## 1.0.0 — 2026-12-12

- Initial public release of **Vokuhila** — a Codex-only advisory quality and anti-shortcut plugin.
- **Model-adaptive `UserPromptSubmit` hook (`vokuhila-hook.js`):**
  - `Terra` / `Luna` → 6-point robustness & autonomy profile (`CONTEXT_ROBUST`, scoped to code & file changes).
  - `Astra` (6.2 / 6.3) / `Sol` / default → 4-point root-cause & follow-through profile (`CONTEXT_PRINCIPLES`).
  - On-demand `$vokuhila` / `/vokuhila` (or `VOKUHILA_MODE=full`) → deep verification (`CONTEXT_FULL`).
  - `VOKUHILA_MODE=off` → completely silent.
- **Hardened, zero-dependency, best-effort fail-open design:** Shell-neutral launcher (`codex-hooks.json` → `run-hook.cjs`) requiring an absolute plugin root (`CODEX_PLUGIN_ROOT` prioritized), bounded `stdin` (1 MB), bounded read-only `config.toml` check (512 KB, `O_NOFOLLOW | O_NONBLOCK` where supported), and tested across POSIX `sh`, `bash`, Windows `powershell.exe`, `pwsh`, and Git Bash.
- **Generic Ponytail conflict notice:** Tracks enabled state per plugin key across standard `[plugins."ponytail@..."]` tables, inline tables, top-level dotted keys, and relative dotted keys under `[plugins]`, emitting a static conflict notice without echoing config contents.
