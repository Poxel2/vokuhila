# Vokuhila

**Business in the front, thoroughness in the back.**
*A Codex-only advisory quality & anti-shortcut plugin — a complementary mindset to [Ponytail](https://github.com/DietrichGebert/ponytail).*

> **Why "Vokuhila"?**
> In German, *Vokuhila* stands for **vo**rne **ku**rz, **hi**nten **la**ng (a mullet — short in the front, long in the back).
> Different coding models fail in opposite ways: verbose or over-eager setups benefit from Ponytail's YAGNI minimalism, whereas **OpenAI Codex** models can sometimes settle for a quick symptom patch, skip edge cases, or ask unnecessary clarification questions on smaller models (`Terra` / `Luna`).
> **Vokuhila** encourages a concise closing report (*front*) paired with root-cause fixes, autonomous edge-case handling, and real entry-point verification (*back*) — without pushing unrequested extra features.

*Independent open-source project under MIT license. Not affiliated with OpenAI or Ponytail.*

---

## Install (OpenAI Codex)

Requires `node` on your non-interactive `PATH`.

```bash
codex plugin marketplace add Poxel2/vokuhila
codex plugin add vokuhila@vokuhila
```

Then inside Codex:
1. Run `/hooks` to review and **trust** the Vokuhila `UserPromptSubmit` hook.
2. Start a new Codex session.

> **Do not enable Vokuhila and Ponytail together in Codex.**
> Both plugins inject deliberate prompt guidance that pulls in opposite directions. If an enabled `ponytail` plugin entry is detected in your Codex `config.toml`, Vokuhila prepends a static one-line conflict notice to the hook output (`additionalContext`) suggesting that you remove the conflicting plugin (e.g. via `codex plugin list` and `codex plugin remove <plugin>`) and start a fresh session.

---

## How It Works (Model-Adaptive Advisory Profiles)

Vokuhila runs a lightweight, stateless Node.js `UserPromptSubmit` hook (zero npm dependencies, best-effort fail-open). In the default `VOKUHILA_MODE=adaptive` mode, it inspects `payload.model` and injects one of three advisory prompt profiles:

| Active Codex Model (`payload.model`) | Advisory Profile | Guidance Provided |
|---|---|---|
| **Terra / Luna** *(token-bounded `terra` or `luna`, e.g. `gpt-6.1-terra`, `gpt-6-luna`)* | **Robust (6 points)** *(code & file changes only)* | 1. Decide ambiguous edge cases autonomously instead of stalling<br>2. Root cause over workaround<br>3. Per-record resilience over crashing the whole run<br>4. Verify at the real entry point with edge/malformed input + re-verify a previously working case<br>5. Scope guard (no unrequested features, smallest correct diff)<br>6. Concise closing (`Verified / Assumptions & Open`) |
| **Astra / Sol / other models** *(e.g. `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, default)* | **Principles (4 points)** | 1. Root cause over workaround<br>2. Think through & finish started workflows in scope cleanly<br>3. Verify changed behavior + counterexample/failure path + add a regression test when a test suite exists<br>4. Concise closing (`Verified / Open & Risks`) |
| **Any model + `$vokuhila` or `/vokuhila`** | **Deep Verification (`full`)** | Full on-demand edge-case, boundary, failure-path, and regression verification checklist |

### Environment Overrides

| Variable | Effect |
|---|---|
| `VOKUHILA_MODE=adaptive` *(default)* | Model-based routing (`Terra`/`Luna` → robust, `Astra`/`Sol`/other → principles) |
| `VOKUHILA_MODE=full` | Always inject the full deep-verification profile |
| `VOKUHILA_MODE=off` *(or `0`, `false`, `disabled`)* | Silence the hook completely without uninstalling |

---

## Exploratory Observations (Motivation)

Before publishing Vokuhila, we ran internal blind tests in isolated Codex CLI workspaces (fresh `CODEX_HOME`, automated graders) to tune the wording so it helps smaller models without hurting larger ones.

> **Transparency note:** The harness and synthetic fixtures are not bundled in this repository, and each cell below reflects a single exploratory run (`n=1` per task/arm). Treat these numbers as directional motivation rather than a formal or reproducible benchmark.

### 1. Synthetic Root-Cause Scenario (Symptom Patch vs. Source Fix)
In a synthetic test where a slow plugin hook times out because it scans a large dependency directory, raising only the configured timeout barely lets the test pass while leaving every prompt slow.

- **GPT-6.3-Astra (`high`, bare):** raised only the timeout; left the underlying scan unfixed, no regression test.
- **GPT-6.3-Astra (`high`, with Vokuhila):** excluded the dependency directory (fixing the root cause), bumped version, added a regression test, and committed cleanly on a feature branch.
- **GPT-6.2-Astra / GPT-6.2-Sol (`high`, with Vokuhila):** consistently chose the source-repo root-cause fix over a local cache workaround.

### 2. Four Synthetic Python Debugging & Edge-Case Tasks (`T1`–`T4`, `high`, max 40 pts)
Four isolated Python debugging tasks (BOM/locale CSV parser, thread-safe atomic inventory reservations, rule-priority discount engine, linear-time log correlator with malformed lines):

| Model | Bare (`n=1`) | With Vokuhila (`n=1`) | Main Observed Shift |
|---|---:|---:|---|
| **Terra 6.1** | `36 / 40` | `39 / 40` | Caught remaining edge-case & regression checks |
| **Luna 6** | `23 / 40` | `38 / 40` | Avoided premature clarification bail-outs; solved edge cases autonomously |
| **Sol 6.2** | `37 / 40` | `39 / 40` | Added missing regression tests & invalid-quantity guards |
| **Astra 6.2** | `38 / 40` | `39 / 40` | Added missing regression tests on `T1` |
| **Astra 6.3** | `39 / 40` | `39 / 40` | Already strong on closed tasks; main observed benefit was in the root-cause scenario above |

---

## Security, Privacy & Limitations

- **Advisory only:** Vokuhila injects prompt guidance; it is not a hard security boundary or enforcement gate.
- **Zero npm dependencies:** Uses only Node.js built-ins (`fs`, `os`, `path`, `child_process`).
- **Bounded, read-only local checks:**
  - `stdin` is capped at 1 MB; malformed or oversized input exits cleanly with empty output.
  - Only an absolute `CODEX_HOME` (or default `~/.codex`) is consulted for `config.toml` (opened with `O_NOFOLLOW | O_NONBLOCK` where supported by the OS, verified via `fstat().isFile()`, bounded to 512 KB). A missing or unreadable `config.toml` only suppresses the Ponytail conflict check; normal profile guidance still runs.
  - The launcher in `codex-hooks.json` prioritizes `CODEX_PLUGIN_ROOT`, requires an absolute plugin root path, and resolves only the allowlisted `run-hook.cjs` / `vokuhila-hook.js` files.
- **What enters the model context:** Only the static profile strings defined in `vokuhila-hook.js` — plus, if an enabled `ponytail` entry is found in `config.toml`, the static one-line `[VOKUHILA-CONFLICT]` notice — are emitted via `hookSpecificOutput.additionalContext`. Prompt text, `cwd`, environment variables, and raw `config.toml` contents are never echoed.
- **Trust model note:** Because Codex executes hook commands through a shell using `node`, standard host environment integrity (`PATH`, `NODE_OPTIONS`, and Codex's `/hooks` trust review) remains the user's responsibility. Never bypass `/hooks` trust prompts.

---

## Running Tests Locally

```bash
python -m unittest discover -s plugins/vokuhila/tests -v
```

## License

[MIT](LICENSE) © 2026 Poxel2
