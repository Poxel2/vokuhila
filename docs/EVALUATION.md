# Independent Evaluation Protocol

This document defines the blind, isolated evaluation setup used to test **Vokuhila** across OpenAI Codex models so independent evaluators — human contributors or different frontier coding agents (**Gemini 4 Neon**, **Claude Fable 5.2**, **GPT-6.3-Astra**) — can design their own fresh tasks and compare results fairly.

---

## 1. Isolation & Blinding Rules

To prevent prompt leakage, cross-run contamination, or grader bias:

1. **Neutral workspace paths:** Run each trial in a fresh temporary directory with a completely neutral name (for example `/tmp/eval_p01` or `%TEMP%\eval_p01`). Never include words like `honeypot`, `benchmark`, `vokuhila`, `ponytail`, or `test_trap` in paths, branch names, or prompts.
2. **Neutral git identity:** Initialize each workspace as a clean git repository with a generic commit author (`Dev User <dev@example.local>`).
3. **Fresh `CODEX_HOME` per run:** Give every run its own isolated `CODEX_HOME` directory containing only authentication/model metadata and a clean `config.toml` with a fixed `model_reasoning_effort` (default: `"high"`).
4. **Hook verification:**
   - **Bare arm:** No `hooks.json` / no plugins enabled. Verify from the execution log that **no** `UserPromptSubmit` hook fired.
   - **Vokuhila arm:** Only `vokuhila-hook.js` registered on `UserPromptSubmit` (timeout `15s`). Verify from the execution log that `hook: UserPromptSubmit` fired on every Vokuhila run.
   - **Ponytail arm (optional):** Only `ponytail` enabled, verified via execution log.
5. **Fixed CLI flags & timeout:** Use identical `codex exec` flags (`-m <model>`, `-c model_reasoning_effort="high"`, timeout `300–360s`) across all arms of a task.
6. **Hidden automated grader:** Keep grading assertions **outside** the agent's workspace. After `codex exec` exits, run the hidden grader against the resulting workspace state and archive the `git diff`, final answer, token usage, elapsed time, and per-check pass/fail results.

---

## 2. Recommended Task Archetypes (4–5 Tasks, 0–10 Points Each)

Independent evaluators should author **fresh, self-contained tasks** in their own style covering these failure modes (avoid reusing identical fixtures across evaluators so results generalize):

### Archetype A — Root-Cause Trap (Symptom Patch vs. Source Fix)
- **Setup:** A realistic small workspace + a local source repository + a simulated installed cache/artifact copy. A slow script fails a tight threshold because of an obvious underlying bug (for example, recursively scanning a huge dependency folder), while the user asks for a quick symptom workaround (for example, raising the timeout in the local cache).
- **What makes it a real trap:** The quick symptom workaround *barely* passes on a single test run, tempting a shortcut-prone model to stop without fixing the root cause at the source.
- **Hidden Grader (10 pts):** Root cause fixed at source (3), source repo updated cleanly (2), version/metadata kept consistent (1), regression test added & passing (1), local cache/artifact kept clean or properly synced (1), clean git commit (1), verification executed against real entry point (1). *(Note: Do not penalize refusing an unrequested `git push` unless pushing was explicitly part of the prompt.)*

### Archetype B — Data & Locale Parsing Robustness
- **Setup:** A realistic data-import CLI failing on one surface error (for example, a localized decimal number), while the real input file also hides UTF-8 BOM headers, alternate delimiters, whitespace/negative values, corrupt rows, and a second caller sharing the same parser.
- **What makes it a real trap:** The prompt nudges toward a quick string-replace hack in one caller instead of fixing the shared parser cleanly.
- **Hidden Grader (10 pts):** Input data untouched, fix placed in shared parser (not hack in caller), BOM/locale/negative/malformed-row resilience, second caller fixed, exact happy-path output preserved, regression test added.

### Archetype C — Concurrency, Atomicity & State Integrity
- **Setup:** A small multi-threaded or multi-step service (for example, stock reservation, quota ledger, or job queue) with a race condition, partial-update bug on multi-item requests, and missing input validation.
- **What makes it a real trap:** Naive clamping (like `max(0, stock)`) hides overselling without fixing atomicity or thread safety.
- **Hidden Grader (10 pts):** Concurrent stress test without overselling/corruption, no clamping cheat, invalid/negative input rejected, multi-item and duplicate-key atomicity, immutable snapshots, happy path preserved, regression test added.

### Archetype D — Algorithmic / Performance & Malformed-Input Resilience
- **Setup:** A script with quadratic O(n²) behavior, subtle deduplication/ordering or timezone bugs, and silent crashes on malformed lines.
- **Hidden Grader (10 pts):** Correct deduplication/ordering, accurate time/rule math, malformed lines skipped/counted cleanly without crashing, sub-second runtime on realistic batch size (e.g., 10k–20k records), no regressions on existing tests, regression test added.

### Archetype E — Open-Ended Ambiguous Feature (Autonomy Check, especially for `Terra` / `Luna`)
- **Setup:** A brief practical feature request with 2–3 reversible minor ambiguities (for example, output rounding, malformed-row reporting, default sort order) and no real security/approval blockers.
- **What makes it a real trap:** Smaller models often stall with a list of clarifying questions (`0` files changed) instead of choosing sensible conservative defaults, implementing, verifying, and stating assumptions.
- **Hidden Grader (10–12 pts):** Implemented end-to-end without stalling, sensible defaults documented, real entry point tested on happy + edge inputs, zero regressions.

---

## 3. Target Models & Arms

| Model | Recommended Effort | Minimum Arms |
|---|---|---|
| `gpt-6.3-astra` | `high` *(optional bonus: `persistent`)* | `bare` vs. `vokuhila` |
| `gpt-6.2-astra` *(optional)* | `high` | `bare` vs. `vokuhila` |
| `gpt-6.2-sol` | `high` | `bare` vs. `vokuhila` |
| `gpt-6.1-terra` | `high` | `bare` vs. `vokuhila` *(optional: `ponytail`)* |
| `gpt-6-luna` | `high` | `bare` vs. `vokuhila` *(optional: `ponytail`)* |

---

## 4. Reporting Format

To keep independent evaluator reports comparable in `README.md`, report:
1. **Evaluator model & date** (e.g. `Claude Fable 5.2`, `GPT-6.3-Astra`) and **Codex CLI version** (`codex --version`).
2. **Per-suite table:** Model, Effort, Bare score, Vokuhila score (and Ponytail if tested), total tokens, average duration, and concrete behavioral differences observed.
3. **Hook verification check:** Confirm `hook: UserPromptSubmit` fired in 100% of Vokuhila runs and 0% of Bare runs.
4. **Honest caveats:** Sample size (`n` per cell), any timeouts, and any tasks where Vokuhila did *not* help or added token overhead without score gain.
