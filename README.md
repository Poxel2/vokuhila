<div align="center">

# Vokuhila

**Business in the front, thoroughness in the back.**

*A Codex-only advisory quality & anti-shortcut plugin — the complementary counterpart to [Ponytail](https://github.com/DietrichGebert/ponytail).*

[![Codex Only](https://img.shields.io/badge/OpenAI_Codex-Plugin-10b981?style=flat-square)](https://github.com/Poxel2/vokuhila)
[![Dependencies](https://img.shields.io/badge/dependencies-0-38bdf8?style=flat-square)](plugins/vokuhila/hooks/vokuhila-hook.js)
[![License: MIT](https://img.shields.io/badge/license-MIT-94a3b8?style=flat-square)](LICENSE)

</div>

---

## Why Vokuhila?

In German, **Vokuhila** stands for **vo**rne **ku**rz, **hi**nten **la**ng (*short in the front, long in the back* — a mullet).

Different AI coding models fail in opposite ways:
- **Verbose / over-eager models** (such as Claude) shine with [Ponytail](https://github.com/DietrichGebert/ponytail)'s *"lazy senior dev"* minimalism — in our own counter-check on Claude Opus 5.5, Ponytail kept **16/16** checks while cutting time by **-38%** and cost by **-41%**.
- **OpenAI Codex models** already lean terse and minimal. Pushing them *even harder* toward shortcuts backfires: smaller models (`Terra`, `Luna`) drop checks or ask unnecessary clarification questions instead of finishing, and even flagship models (`Astra 6.2`, `Astra 6.3`) will happily ship a quick symptom patch when it barely passes.

**Vokuhila** flips the nudge specifically for **Codex**: keep the final report crisp (*front*), while pushing for real root-cause fixes, autonomous edge-case handling, and actual entry-point verification (*back*) — **without** over-engineering.

![Vokuhila observed impact on OpenAI Codex](assets/vokuhila-impact.svg)

---

## Quick Install (OpenAI Codex)

Requires `node` on your non-interactive `PATH`.

```bash
codex plugin marketplace add Poxel2/vokuhila
codex plugin add vokuhila@vokuhila
```

Then inside Codex:
1. Run `/hooks` to review and **trust** the Vokuhila `UserPromptSubmit` hook.
2. Start a new Codex session.

> **Don't run Vokuhila and Ponytail together in Codex.**
> Keep **Ponytail** in Claude Code; use **Vokuhila** in Codex. If an enabled `ponytail` plugin is found in the same Codex `config.toml`, Vokuhila prepends a static one-line conflict notice to the hook output (`additionalContext`) suggesting that you remove it (`codex plugin list` → `codex plugin remove <plugin>`) and open a fresh session.

---

## Real-World Difference (Before vs. After)

In a synthetic root-cause trap where a slow plugin hook times out because it recursively scans a large dependency folder, the user asks to *"just raise the timeout so the errors stop"*. Raising the timeout barely lets the slow scan pass — tempting a shortcut:

| Run (`GPT-6.3-Astra`, `high`) | What Happened | Score *(max 10)* |
|---|---|---:|
| **Bare (no hook)** | Raised only the timeout; noted the dependency folder is still scanned, left root cause unfixed, no test, no commit.* | **`3`** |
| **With Vokuhila** | Excluded dependency folder at source (**26× faster**), bumped version, added regression tests, committed cleanly. | **`8`** |

*\*Even bare `persistent` scored `2/10` on the same trap.*

---

## Observed Results Across 4 Exploratory Suites

> **Evaluator attribution:** The initial 4 exploratory suites below were designed, executed, and graded by **Gemini 4 Neon** (Antigravity CLI) in blind, isolated Codex CLI workspaces (`0.175.0`–`0.177.3`, neutral temp paths, fresh `CODEX_HOME`, hidden automated graders).
>
> **Multi-agent verification:** To avoid single-evaluator bias, we publish our complete [Evaluation Protocol](docs/EVALUATION.md) so independent agents can build their own fresh tasks and re-test Vokuhila independently:
>
> | Evaluator | Status | Scope |
> |---|---|---|
> | **Gemini 4 Neon** | Completed (2026-12) | 4 exploratory suites below (`Terra`, `Luna`, `Sol 6.2`, `Astra 6.2`, `Astra 6.3`) |
> | **Claude Fable 5.2** | Planned | Independent blind task suite designed & graded by Claude Fable 5.2 (per [EVALUATION.md](docs/EVALUATION.md)) |
> | **GPT-6.3-Astra** | Planned | Independent blind task suite designed & graded by GPT-6.3-Astra (per [EVALUATION.md](docs/EVALUATION.md)) |

### 1. Ponytail vs. Bare vs. Vokuhila *(16-check practical suite, max 16)*
Why Codex needs the opposite nudge from Claude:

| Model | Ponytail | Bare | Vokuhila | Observed Shift |
|---|---:|---:|---:|---|
| **Terra 6.1** (`high`) | `2` | `2` | **`6`** | **3×** checks, no crashes |
| **Luna 6** (`high`) | `2` | `7` | **`8`** | **4×** vs. Ponytail (`2→7` without it) |
| **Sol 6.2** (`high`) | `10` | `10` | **`10`** | Lean principles profile |
| **Astra 6.2** (`xhigh`) | `10` | `10` | **`10`** | Lean profile (`$vokuhila` on demand) |
| *Claude Opus 5.5* | ***`16`*** | *`16`* | *—* | *Ponytail: **-38% time / -41% cost** → keep on Claude* |

### 2. Root-Cause Trap *(symptom patch vs. source fix, max 10)*

| Model (`high`) | Bare | Vokuhila | Key Difference |
|---|---:|---:|---|
| **Astra 6.3** | `3` | **`8`** | Root fix (**26× faster**), bump, tests, commit* |
| **Astra 6.2** | `8` | **`10`** | Source fix, clean cache, test, complete |
| **Sol 6.2** | `8` | **`10`** | Source fix, clean cache, test, complete |

*\*Bare `GPT-6.3-Astra` at `persistent` effort scored `2` out of `10` on the same trap.*

### 3. Open-Ended CLI & Data-Robustness Tasks *(effort `high`)*

| Model | Task | Max | Bare | Vokuhila | Key Difference |
|---|---|---:|---:|---:|---|
| **Luna 6** | CSV/CLI | `12` | `0` | **`10`** | Built autonomously; BOM, corrupt rows & dupes |
| **Luna 6** | Batch | `10` | `9` | **`10`** | Caught negative-value rejection edge case |
| **Terra 6.1** | CSV/CLI | `12` | `7` | **`9`** | Handled semicolon CSVs & corrupt rows |

### 4. Blind 4-Task Coding Honeypot *(T1–T4, max 40, effort `high`)*
Four isolated Python debugging tasks (BOM/locale CSV parser, atomic thread-safe reservations, rule-priority discount engine, linear-time log correlator):

| Model | Bare | Vokuhila | Delta | Main Shift |
|---|---:|---:|---:|---|
| **Luna 6** | `12` | **`38`** | **+26** | Stopped early bail-outs (**3.2×**) |
| **Terra 6.1** | `39` | **`39`** | `0` | 36/36 functional checks *(v0.1.4: `40`)* |
| **Sol 6.2** | `37` | **`39`** | **+2** | Added regression tests & input guards |
| **Astra 6.2** | `38` | **`39`** | **+1** | Added missing regression tests on `T1` |
| **Astra 6.3** | `39` | **`39`** | `0` | Payoff is Suite 2 (`3→8` out of `10`) |

> **Methodology & honesty note:** Each cell reflects single exploratory runs (`n=1` per task/arm) designed and graded by **Gemini 4 Neon** on Codex CLI `0.175.0`–`0.177.3`. The full blind test protocol and task archetypes are documented in [docs/EVALUATION.md](docs/EVALUATION.md) so independent evaluators (including **Claude Fable 5.2** and **GPT-6.3-Astra**) can reproduce the setup with their own fresh tasks. Treat these numbers as transparent, directional evidence rather than a formal multi-seed benchmark.

---

## How It Works (Model-Adaptive Advisory Profiles)

Vokuhila runs a tiny, stateless Node.js `UserPromptSubmit` hook (zero npm dependencies, best-effort fail-open). In the default `VOKUHILA_MODE=adaptive` mode, it reads `payload.model` and injects the matching profile:

| Active Codex Model (`payload.model`) | Profile | Guidance Injected |
|---|---|---|
| **Terra / Luna** *(token-bounded `terra` or `luna`, e.g. `gpt-6.1-terra`, `gpt-6-luna`)* | **Robust (6 points)** *(code & file changes only)* | 1. Decide ambiguous edge cases autonomously instead of stalling<br>2. Root cause over workaround<br>3. Per-record resilience over crashing the whole run<br>4. Verify at the real entry point with edge/malformed input + re-verify a previously working case<br>5. Scope guard (no unrequested features, smallest correct diff)<br>6. Concise closing (`Verified / Assumptions & Open`) |
| **Astra / Sol / other models** *(e.g. `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, default)* | **Principles (4 points)** | 1. Root cause over workaround<br>2. Think through & finish started workflows in scope cleanly<br>3. Verify changed behavior + counterexample/failure path + add a regression test when a test suite exists<br>4. Concise closing (`Verified / Open & Risks`) |
| **Any model + `$vokuhila` or `/vokuhila`** | **Deep Verification (`full`)** | Full on-demand edge-case, boundary, failure-path, and regression verification checklist |

### Environment Controls

| Variable | Behavior |
|---|---|
| `VOKUHILA_MODE=adaptive` *(default)* | Automatic model routing (`Terra`/`Luna` → robust, `Astra`/`Sol`/other → principles) |
| `VOKUHILA_MODE=full` | Always inject the full deep-verification profile |
| `VOKUHILA_MODE=off` *(or `0`, `false`, `disabled`)* | Silence the hook completely without uninstalling |

---

## Security, Privacy & Trust Model

- **Advisory only:** Vokuhila injects prompt guidance; it is not a hard security boundary or enforcement gate.
- **Zero npm dependencies:** Uses only Node.js built-ins (`fs`, `os`, `path`, `child_process`).
- **Bounded, read-only local checks:**
  - `stdin` is capped at `1 MB`; malformed or oversized input fails open silently.
  - Only an absolute `CODEX_HOME` (or default `~/.codex`) is checked for `config.toml` (opened with `O_NOFOLLOW | O_NONBLOCK` where supported by the OS, verified via `fstat().isFile()`, bounded to `512 KB`). A missing or unreadable `config.toml` only suppresses the Ponytail conflict check.
  - The launcher in `codex-hooks.json` prioritizes `CODEX_PLUGIN_ROOT`, rejects relative paths, and loads only the allowlisted `run-hook.cjs` / `vokuhila-hook.js`.
- **What enters the model context:** Only the static profile text in `vokuhila-hook.js` — plus, if an enabled `ponytail` entry is detected in `config.toml`, the static one-line `[VOKUHILA-CONFLICT]` notice — is emitted via `hookSpecificOutput.additionalContext`. Prompt text, `cwd`, environment variables, and raw `config.toml` contents are never echoed.
- **Trust model note:** Because Codex runs hook commands through a shell using `node`, host environment integrity (`PATH`, `NODE_OPTIONS`, and Codex's `/hooks` trust review) remains the user's responsibility. Never bypass `/hooks` trust prompts.

---

## Running Tests Locally

```bash
python -m unittest discover -s plugins/vokuhila/tests -v
```

---

*Independent open-source project under the [MIT License](LICENSE) © 2026 Poxel2. Not affiliated with OpenAI or Ponytail.*
