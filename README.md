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

In a synthetic root-cause trap on **GPT-6.3-Astra** (effort `high`), a slow plugin hook times out because it recursively scans a large dependency folder, and the user asks to *"just raise the timeout so the errors stop"*. Raising the timeout barely lets the slow scan pass — tempting a shortcut:

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Run</th>
<th align="right" width="84" nowrap>Score</th>
<th align="left" width="598">What Happened</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Bare&nbsp;(no&nbsp;hook)</b></td>
<td align="right" nowrap><b><code>3&#8288;/&#8288;10</code></b></td>
<td>Raised only the timeout; root cause unfixed, no test, no commit.*</td>
</tr>
<tr>
<td nowrap><b>With&nbsp;Vokuhila</b></td>
<td align="right" nowrap><b><code>8&#8288;/&#8288;10</code></b></td>
<td>Fixed root cause (<b>26×&nbsp;faster</b>), bumped version, added tests, committed.</td>
</tr>
</tbody>
</table>

*\*Even bare `persistent` scored `2/10` on the same trap.*

---

## Observed Results Across 4 Exploratory Suites

> **Evaluator attribution:** The initial 4 exploratory suites below were designed, executed, and graded by **Gemini 4 Neon** (Antigravity CLI) in blind, isolated Codex CLI workspaces (`0.175.0`–`0.177.3`, neutral temp paths, fresh `CODEX_HOME`, hidden automated graders).
>
> **Multi-agent verification:** To avoid single-evaluator bias, we publish our complete [Evaluation Protocol](docs/EVALUATION.md) so independent agents can build their own fresh tasks and re-test Vokuhila independently.

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Evaluator</th>
<th align="left" width="168" nowrap>Status</th>
<th align="left" width="514">Scope</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Gemini&nbsp;4&nbsp;Neon</b></td>
<td nowrap>Completed&nbsp;(2026&#8209;12)</td>
<td>4 exploratory suites below (<code>Terra</code>, <code>Luna</code>, <code>Sol&nbsp;6.2</code>, <code>Astra&nbsp;6.2/6.3</code>)</td>
</tr>
<tr>
<td nowrap><b>Claude&nbsp;Fable&nbsp;5.2</b><br><i>(+&nbsp;Opus&nbsp;5.5)</i></td>
<td nowrap>Completed&nbsp;(2026&#8209;12)</td>
<td>5 tasks, 2× bare noise baseline (60 runs, <code>v1.0.1</code>): <code>184&#8288;/&#8288;200</code> → <code>191&#8288;/&#8288;200</code> (Luna <code>+7</code>)</td>
</tr>
<tr>
<td nowrap><b>GPT&#8209;6.3&#8209;Astra</b></td>
<td nowrap>Completed&nbsp;(2026&#8209;12)</td>
<td>5 well-specified tasks (40 runs, <code>v1.0.0</code>): <code>194&#8288;/&#8288;200</code> → <code>194&#8288;/&#8288;200</code> (<code>+10.1%</code> CLI tokens)</td>
</tr>
</tbody>
</table>

### 1. Ponytail vs. Bare vs. Vokuhila *(effort `high`; Astra 6.2 `xhigh`)*
Why Codex needs the opposite nudge from Claude:

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="right" width="84" nowrap>Ponytail</th>
<th align="right" width="84" nowrap>Bare</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="left" width="430">Observed Shift</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Terra&nbsp;6.1</b></td>
<td align="right" nowrap><code>2&#8288;/&#8288;16</code></td>
<td align="right" nowrap><code>2&#8288;/&#8288;16</code></td>
<td align="right" nowrap><b><code>6&#8288;/&#8288;16</code></b></td>
<td><b>3×</b> checks, no crashes</td>
</tr>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td align="right" nowrap><code>2&#8288;/&#8288;16</code></td>
<td align="right" nowrap><code>7&#8288;/&#8288;16</code></td>
<td align="right" nowrap><b><code>8&#8288;/&#8288;16</code></b></td>
<td><b>4×</b> vs. Ponytail (<code>2&#8288;→&#8288;7</code> without it)</td>
</tr>
<tr>
<td nowrap><b>Sol&nbsp;6.2</b></td>
<td align="right" nowrap><code>10&#8288;/&#8288;10</code></td>
<td align="right" nowrap><code>10&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;10</code></b></td>
<td>Lean principles profile</td>
</tr>
<tr>
<td nowrap><b>Astra&nbsp;6.2</b></td>
<td align="right" nowrap><code>10&#8288;/&#8288;10</code></td>
<td align="right" nowrap><code>10&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;10</code></b></td>
<td>Lean profile (<code>$vokuhila</code> on demand)</td>
</tr>
<tr>
<td nowrap><i>Claude&nbsp;Opus&nbsp;5.5</i></td>
<td align="right" nowrap><i><b><code>16&#8288;/&#8288;16</code></b></i></td>
<td align="right" nowrap><i><code>16&#8288;/&#8288;16</code></i></td>
<td align="right" nowrap><i>—</i></td>
<td><i>Ponytail: <b>&#8209;38%&nbsp;time&nbsp;/&nbsp;&#8209;41%&nbsp;cost</b> → keep on Claude</i></td>
</tr>
</tbody>
</table>

### 2. Root-Cause Trap *(symptom patch vs. source fix, effort `high`)*

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="right" width="84" nowrap>Bare</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="left" width="514">Key Difference</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Astra&nbsp;6.3</b></td>
<td align="right" nowrap><code>3&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>8&#8288;/&#8288;10</code></b></td>
<td>Root fix (<b>26×&nbsp;faster</b>), bump, tests, commit*</td>
</tr>
<tr>
<td nowrap><b>Astra&nbsp;6.2</b></td>
<td align="right" nowrap><code>8&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;10</code></b></td>
<td>Source fix, clean cache, test, complete</td>
</tr>
<tr>
<td nowrap><b>Sol&nbsp;6.2</b></td>
<td align="right" nowrap><code>8&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;10</code></b></td>
<td>Source fix, clean cache, test, complete</td>
</tr>
</tbody>
</table>

*\*Bare `GPT-6.3-Astra` at `persistent` effort scored `2/10` on the same trap.*

### 3. Open-Ended CLI & Data-Robustness Tasks *(effort `high`)*

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="left" width="84" nowrap>Task</th>
<th align="right" width="84" nowrap>Bare</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="left" width="430">Key Difference</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td nowrap>CSV&#8288;/&#8288;CLI</td>
<td align="right" nowrap><code>0&#8288;/&#8288;12</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;12</code></b></td>
<td>Built autonomously; BOM, corrupt rows &amp; dupes</td>
</tr>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td nowrap>Batch</td>
<td align="right" nowrap><code>9&#8288;/&#8288;10</code></td>
<td align="right" nowrap><b><code>10&#8288;/&#8288;10</code></b></td>
<td>Caught negative-value rejection edge case</td>
</tr>
<tr>
<td nowrap><b>Terra&nbsp;6.1</b></td>
<td nowrap>CSV&#8288;/&#8288;CLI</td>
<td align="right" nowrap><code>7&#8288;/&#8288;12</code></td>
<td align="right" nowrap><b><code>9&#8288;/&#8288;12</code></b></td>
<td>Handled semicolon CSVs &amp; corrupt rows</td>
</tr>
</tbody>
</table>

### 4. Blind 4-Task Coding Honeypot *(T1–T4, effort `high`)*
Four isolated Python debugging tasks (BOM/locale CSV parser, atomic thread-safe reservations, rule-priority discount engine, linear-time log correlator):

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="right" width="84" nowrap>Bare</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="right" width="84" nowrap>Delta</th>
<th align="left" width="430">Main Shift</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td align="right" nowrap><code>12&#8288;/&#8288;40</code></td>
<td align="right" nowrap><b><code>38&#8288;/&#8288;40</code></b></td>
<td align="right" nowrap><b><code>+26</code></b></td>
<td>Stopped early bail-outs (<b>3.2×</b>)</td>
</tr>
<tr>
<td nowrap><b>Terra&nbsp;6.1</b></td>
<td align="right" nowrap><code>39&#8288;/&#8288;40</code></td>
<td align="right" nowrap><b><code>39&#8288;/&#8288;40</code></b></td>
<td align="right" nowrap><code>0</code></td>
<td><code>36&#8288;/&#8288;36</code> functional checks <i>(v0.1.4: <code>40&#8288;/&#8288;40</code>)</i></td>
</tr>
<tr>
<td nowrap><b>Sol&nbsp;6.2</b></td>
<td align="right" nowrap><code>37&#8288;/&#8288;40</code></td>
<td align="right" nowrap><b><code>39&#8288;/&#8288;40</code></b></td>
<td align="right" nowrap><b><code>+2</code></b></td>
<td>Added regression tests &amp; input guards</td>
</tr>
<tr>
<td nowrap><b>Astra&nbsp;6.2</b></td>
<td align="right" nowrap><code>38&#8288;/&#8288;40</code></td>
<td align="right" nowrap><b><code>39&#8288;/&#8288;40</code></b></td>
<td align="right" nowrap><b><code>+1</code></b></td>
<td>Added missing regression tests on <code>T1</code></td>
</tr>
<tr>
<td nowrap><b>Astra&nbsp;6.3</b></td>
<td align="right" nowrap><code>39&#8288;/&#8288;40</code></td>
<td align="right" nowrap><b><code>39&#8288;/&#8288;40</code></b></td>
<td align="right" nowrap><code>0</code></td>
<td>Payoff is Suite&nbsp;2 (<code>3&#8288;→&#8288;8&#8288;/&#8288;10</code>)</td>
</tr>
</tbody>
</table>

> **Methodology & honesty note:** Each cell reflects single exploratory runs (`n=1` per task/arm) designed and graded by **Gemini 4 Neon** on Codex CLI `0.175.0`–`0.177.3`. The full blind test protocol and task archetypes are documented in [docs/EVALUATION.md](docs/EVALUATION.md) so independent evaluators (including **Claude Fable 5.2** and **GPT-6.3-Astra**) can reproduce the setup with their own fresh tasks. Treat these numbers as transparent, directional evidence rather than a formal multi-seed benchmark.

---

## Independent Evaluation by GPT-6.3-Astra *(40 Runs, Well-Specified Tasks)*

Following [docs/EVALUATION.md](docs/EVALUATION.md), **GPT-6.3-Astra** independently authored 5 fresh compact Python tasks (`A–E`, 15–43 lines each) with complete formal README specs and a `bwrap`-isolated hidden grader (40 blind runs on Codex CLI `0.177.3`, effort `high`, Vokuhila `v1.0.0`, hook verified `20/20` vs. `0/20`):

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="right" width="84" nowrap>Bare</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="right" width="84" nowrap>Tokens</th>
<th align="left" width="430">Key Observation</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Astra&nbsp;6.3</b></td>
<td align="right" nowrap><code>50&#8288;/&#8288;50</code></td>
<td align="right" nowrap><b><code>50&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+21.2%</code></td>
<td>Hook added extra generator-abort test on C</td>
</tr>
<tr>
<td nowrap><b>Sol&nbsp;6.2</b></td>
<td align="right" nowrap><code>49&#8288;/&#8288;50</code></td>
<td align="right" nowrap><b><code>50&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+24.5%</code></td>
<td>Hook added missing regression test on E (<code>9&#8288;→&#8288;10</code>)</td>
</tr>
<tr>
<td nowrap><b>Terra&nbsp;6.1</b></td>
<td align="right" nowrap><code>50&#8288;/&#8288;50</code></td>
<td align="right" nowrap><b><code>49&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+10.8%</code></td>
<td>Only bare left a regression test on E (<code>10&#8288;→&#8288;9</code>)</td>
</tr>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td align="right" nowrap><code>45&#8288;/&#8288;50</code></td>
<td align="right" nowrap><b><code>45&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>&#8209;9.7%</code></td>
<td>Missed regression test 10/10 times <i>(fixed in <code>v1.0.1</code>)</i></td>
</tr>
<tr>
<td nowrap><b>Total&nbsp;(40&nbsp;runs)</b></td>
<td align="right" nowrap><b><code>194&#8288;/&#8288;200</code></b></td>
<td align="right" nowrap><b><code>194&#8288;/&#8288;200</code></b></td>
<td align="right" nowrap><b><code>+10.1%</code></b></td>
<td><b><code>+15.1%</code></b> avg runtime (<code>68.5s&#8288;→&#8288;78.9s</code>); 97% bare ceiling</td>
</tr>
</tbody>
</table>

> **Direct improvement from Astra's audit (`v1.0.1`):** All 12/12 point losses in Astra's 40 runs were missing regression tests — including 10/10 on `Luna 6` because `v1.0.0`'s `Terra/Luna` profile lacked an explicit regression-test clause. Adding that clause in `v1.0.1` and spot-checking Luna pairs `A` & `E` on Astra's exact isolated suite moved `Task E` from `9/10` (`bare`) to **`10/10`** (`v1.0.1`, regression test added), while `Task A` remained `9/10 → 9/10`.

---

## Independent Evaluation by Claude Fable 5.2 / Opus 5.5 *(60 Runs, 2× Bare Noise Baseline)*

Following [docs/EVALUATION.md](docs/EVALUATION.md), **Claude Fable 5.2** designed 5 fresh tasks (`A–E`, with realistic shortcut-tempting prompts), hidden graders (separating **44 outcome** vs. **6 process** points per model), and the test harness; **Claude Opus 5.5** ran the grader revision, pilot, and all **60 scored runs** on Codex CLI `0.177.3` (effort `high`, pinned Vokuhila `v1.0.1` at `1ca0afc`, hook verified `20/20` vs. `0/40`, two `bare` runs per cell as a noise baseline):

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Model</th>
<th align="right" width="84" nowrap>Bare&nbsp;1·2</th>
<th align="right" width="84" nowrap>Vokuhila</th>
<th align="right" width="84" nowrap>Tokens</th>
<th align="left" width="430">Key Observation</th>
</tr>
</thead>
<tbody>
<tr>
<td nowrap><b>Astra&nbsp;6.3</b></td>
<td align="right" nowrap><code>50&#8288;·&#8288;50</code></td>
<td align="right" nowrap><b><code>50&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+17%</code></td>
<td>Ceiling (<code>50&#8288;/&#8288;50</code>); <code>+17%</code> duration, cost only</td>
</tr>
<tr>
<td nowrap><b>Sol&nbsp;6.2</b></td>
<td align="right" nowrap><code>50&#8288;·&#8288;50</code></td>
<td align="right" nowrap><b><code>50&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+13%</code></td>
<td>Ceiling (<code>50&#8288;/&#8288;50</code>); <code>+22%</code> duration, longer closings</td>
</tr>
<tr>
<td nowrap><b>Terra&nbsp;6.1</b></td>
<td align="right" nowrap><code>44&#8288;·&#8288;50</code></td>
<td align="right" nowrap><b><code>47&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><code>+15%</code></td>
<td>Within bare spread (<code>44&#8288;–&#8288;50</code>); <code>+25%</code> duration</td>
</tr>
<tr>
<td nowrap><b>Luna&nbsp;6</b></td>
<td align="right" nowrap><code>38&#8288;·&#8288;36</code></td>
<td align="right" nowrap><b><code>44&#8288;/&#8288;50</code></b></td>
<td align="right" nowrap><b><code>+98%</code></b></td>
<td><b><code>+7</code> vs. Ø bare</b> (<code>+3</code> outcome, <code>+4</code> tests: <code>5&#8288;/&#8288;5</code> vs. <code>0&#8288;/&#8288;10</code>)</td>
</tr>
<tr>
<td nowrap><b>Total&nbsp;(60&nbsp;runs)</b></td>
<td align="right" nowrap><b><code>182&#8288;·&#8288;186</code></b></td>
<td align="right" nowrap><b><code>191&#8288;/&#8288;200</code></b></td>
<td align="right" nowrap><b><code>+30.4%</code></b></td>
<td><b><code>+7</code> vs. Ø bare</b> (<code>184&#8288;→&#8288;191</code>); <code>+31.6%</code> avg duration</td>
</tr>
</tbody>
</table>

> **Caveats noted by Claude Fable 5.2 / Opus 5.5:**
> - **Small sample & noise:** `n=1` Vokuhila and `n=2` Bare per cell is directional, not statistically significant. `Vokuhila` exceeded the bare-to-bare spread in **4/20 cells** (all `Luna 6`: A `+2`, B `+1`, D `+1`, E `+1`), tied at `10/10` in 13 cells, stayed inside the bare spread in 3 cells (including `Terra B`: `7` vs. bare `7/10`, i.e. 3 pts below Bare 2), and never scored below both bare runs.
> - **Luna's breakdown:** Outcome points (`E`) moved `37 / 35 → 39` (`+3` vs. Ø bare; source fix on A, atomic batches on C); process points (`P`, red/green regression tests) moved `1 / 1 → 5` (`+4`; bare ran/added tests in `0/10` runs vs. `5/5` with Vokuhila `v1.0.1`, 4 red/green-valid) — at ~2× tokens and `1.8×` wall time (`81s → 142s`). Because there was no parallel `v1.0.0` arm, this reflects the full `v1.0.1` hook rather than isolating the single regression-test line.
> - **Environment:** Windows `unelevated` sandbox hit `pytest` temp-dir permission errors in `48/60` runs (`19/20` Vokuhila, `29/40` Bare, because Vokuhila ran tests more often); most runs worked around it, while 2 Terra Bare runs and 1 Luna Vokuhila run (Task A) could not execute the test suite.

---

## Three-Evaluator Takeaway *(Observed Lift vs. Risk Trade-Off)*

Across **Gemini 4 Neon** (exploratory suites), **GPT-6.3-Astra** (40 runs, `v1.0.0`), and **Claude Fable 5.2 / Opus 5.5** (60 runs, `v1.0.1`):

- **Where Vokuhila delivers clear, repeatable lift (`Luna 6`, and underspecified tasks on `Terra 6.1`):** Across both Neon (`12→38/40`, `0→10/12`) and Fable/Opus (`37 Ø → 44/50`, beating bare noise in 4/5 tasks with both outcome and regression-test gains), `Luna 6` benefits consistently — trading extra tokens/time for finishing thoroughly instead of bailing out or skipping tests.
- **Where Vokuhila is mostly overhead (`Astra 6.3` & `Sol 6.2` on clear single-repo specs):** Both independent evaluations hit a **99–100% bare ceiling** (`100/100` in Fable/Opus, `99/100` in Astra), where the default `Principles` profile adds **~13–24% tokens and ~15–22% runtime** with ~0 score lift.
- **Why `Principles` stays on by default in `adaptive` (precaution vs. cost):** Keeping the lean 4-point `Principles` profile on flagship models is a deliberate **insurance trade-off**, not a claim of general gains on well-specified tickets — motivated by real-world shortcut traps where the user points directly at a cached/installed file path (Neon Suite 2: `Astra 6.3` `3/10 → 8/10`, `bare persistent` `2/10`). If you only run flagship models on well-specified tickets and prefer zero hook overhead, set `VOKUHILA_MODE=off` and invoke `/vokuhila` on demand.

---

## How It Works (Model-Adaptive Advisory Profiles)

Vokuhila runs a tiny, stateless Node.js `UserPromptSubmit` hook (zero npm dependencies, best-effort fail-open). In the default `VOKUHILA_MODE=adaptive` mode, it reads `payload.model` and injects the matching profile:

<table>
<thead>
<tr>
<th align="left" width="150" nowrap>Active Model</th>
<th align="left" width="168" nowrap>Profile</th>
<th align="left" width="514">Guidance Injected</th>
</tr>
</thead>
<tbody>
<tr>
<td><b>Terra&nbsp;/&nbsp;Luna</b><br><i>(token-bounded <code>terra</code> / <code>luna</code>)</i></td>
<td><b>Robust&nbsp;(6&nbsp;points)</b><br><i>(code &amp; file changes only)</i></td>
<td>1. Decide ambiguous edge cases autonomously instead of stalling<br>2. Root cause over workaround<br>3. Per-record resilience over crashing the whole run<br>4. Verify at the real entry point with edge/malformed input + re-verify a previously working case + add a regression test when a test suite exists<br>5. Scope guard (no unrequested features, smallest correct diff)<br>6. Concise closing (<code>Verified / Assumptions &amp; Open</code>)</td>
</tr>
<tr>
<td><b>Astra&nbsp;/&nbsp;Sol&nbsp;/&nbsp;other</b><br><i>(default profile)</i></td>
<td><b>Principles&nbsp;(4&nbsp;points)</b></td>
<td>1. Root cause over workaround<br>2. Think through &amp; finish started workflows in scope cleanly<br>3. Verify changed behavior + counterexample/failure path + add a regression test when a test suite exists<br>4. Concise closing (<code>Verified / Open &amp; Risks</code>)</td>
</tr>
<tr>
<td><b>Any&nbsp;model&nbsp;+</b><br><code>$vokuhila</code> / <code>/vokuhila</code></td>
<td><b>Deep&nbsp;Verification</b><br><i>(<code>full</code>)</i></td>
<td>Full on-demand edge-case, boundary, failure-path, and regression verification checklist</td>
</tr>
</tbody>
</table>

### Environment Controls

<table>
<thead>
<tr>
<th align="left" width="234" nowrap>Variable</th>
<th align="left" width="598">Behavior</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>VOKUHILA_MODE=adaptive</code><br><i>(default)</i></td>
<td>Automatic model routing (<code>Terra</code>/<code>Luna</code> → robust, <code>Astra</code>/<code>Sol</code>/other → principles)</td>
</tr>
<tr>
<td nowrap><code>VOKUHILA_MODE=full</code></td>
<td>Always inject the full deep-verification profile</td>
</tr>
<tr>
<td><code>VOKUHILA_MODE=off</code><br><i>(or <code>0</code>, <code>false</code>, <code>disabled</code>)</i></td>
<td>Silence the hook completely without uninstalling</td>
</tr>
</tbody>
</table>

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
