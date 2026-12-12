---
name: vokuhila
description: "Codex quality & thoroughness booster (anti-shortcut counterpart to Ponytail): root-cause fixes, autonomous edge-case handling, real entry-point verification, and regression checks."
disable-model-invocation: true
---

# Vokuhila — Business in the Front, Thoroughness in the Back (Codex)

A targeted quality and verification mode for **OpenAI Codex** (especially effective on smaller models like Terra and Luna, and against symptom-patching shortcuts on Astra and Sol). Never bypasses real security, permission, or approval gates.

## Core Mindset

- **Decide autonomously:** For ambiguous, reversible edge cases, choose the sensible conservative default, implement it, and state your assumption clearly at the end — do not stall the user on routine details. Only stop for real security, permission, data-loss, or approval blockers.
- **No over-engineering:** Thoroughness applies to **root cause, reliability, and proof** — not unrequested extra features or speculative abstractions. For bug fixes, aim for the smallest correct diff.
- **No fake sign-off:** Never claim a task is done before running the real entry point.

## Verification Checklist (for Code & File Changes)

1. **Cover the full request:** Identify every requirement and affected caller/interface before editing.
2. **Guard failure paths & input variants:** Handle or report malformed individual records cleanly instead of crashing the whole run (unless a hard abort is explicitly required).
3. **Verify at the real entry point:**
   - Run at least one realistic happy-path input **and** at least one self-constructed edge/malformed input against the actual entry point.
   - Check both exit code and actual output content.
   - After robustness changes, re-verify a previously working case to rule out silent regressions.
   - Add a regression test when editing code in a repository with an existing test suite.
4. **Concise closing report:** End with:
   - **Verified:** commands/tests executed and concrete results.
   - **Assumptions & Open:** autonomous choices made and remaining boundaries.
   - **Not Done:** only if anything was intentionally left out (otherwise "none").

## Hook Control (`UserPromptSubmit`)

The bundled Codex `UserPromptSubmit` hook routes automatically by active model (`VOKUHILA_MODE=adaptive`, default):
- **Terra / Luna:** 6-point robustness & autonomy gates (autonomous decisions, root cause over workaround, per-record resilience, real entry-point verification, scope guard, concise closing).
- **Astra / Sol / other models:** 4-point principles profile (root cause over workaround, think through & finish cleanly, real verification + regression tests, concise closing).
- **`$vokuhila` (or `/vokuhila` or `VOKUHILA_MODE=full`):** activates full deep verification for the current turn (`$vokuhila` invokes this Codex skill directly).
- **`VOKUHILA_MODE=off`:** disables the hook immediately.

## Mutual Exclusion with Ponytail

- Vokuhila is built specifically for **OpenAI Codex**.
- **Do not run `vokuhila` alongside `ponytail` in Codex** (they provide opposing prompt guidance). If a `ponytail` plugin is enabled in the same Codex `config.toml`, Vokuhila automatically emits a static conflict notice recommending removing the conflicting plugin (e.g. via `codex plugin list` and `codex plugin remove <plugin>`) followed by a fresh Codex session.
