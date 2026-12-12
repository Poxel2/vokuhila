#!/usr/bin/env node
'use strict';
// Codex-only UserPromptSubmit advisory hook for Vokuhila.
// Stateless, best-effort fail-open, bounded stdin/config reads, never echoes prompt/cwd/secrets.

const fs = require('fs');
const os = require('os');
const path = require('path');

const VALID_MODES = new Set(['off', 'adaptive', 'full']);
const ROBUST_MODEL_RE = /(^|[-_.])(terra|luna)($|[-_.])/i;
const EXPLICIT_DEEP_RE = /(?:^|[\s(\[{"'`])[/$]vokuhila(?=$|[\s)\]"'`]|[,.;:!?](?=$|\s|[)\]"'`]))/i;
const MAX_CONFIG_BYTES = 512 * 1024;
const MAX_STDIN_BYTES = 1024 * 1024;

// Match any installed ponytail plugin (e.g. ponytail, ponytail@ponytail, ponytail@custom-marketplace)
const PLUGINS_KEY = '(?:plugins|"plugins"|\'plugins\')';
const PONYTAIL_KEY_CAPTURE = '(ponytail|"ponytail(?:@[A-Za-z0-9._-]+)?"|\'ponytail(?:@[A-Za-z0-9._-]+)?\')';
const ENABLED_KEY = '(?:enabled|"enabled"|\'enabled\')';

const PONYTAIL_TABLE_RE = new RegExp(`^\\[\\s*${PLUGINS_KEY}\\s*\\.\\s*${PONYTAIL_KEY_CAPTURE}\\s*\\](?:\\s*#.*)?$`);
const PLUGINS_TABLE_RE = new RegExp(`^\\[\\s*${PLUGINS_KEY}\\s*\\](?:\\s*#.*)?$`);
const ENABLED_LINE_RE = new RegExp(`^${ENABLED_KEY}\\s*=\\s*(true|false)(?:\\s*#.*)?$`);
const DOTTED_PONYTAIL_RE = new RegExp(
  `^${PLUGINS_KEY}\\s*\\.\\s*${PONYTAIL_KEY_CAPTURE}\\s*\\.\\s*${ENABLED_KEY}\\s*=\\s*(true|false)(?:\\s*#.*)?$`,
);
const DOTTED_INLINE_PONYTAIL_RE = new RegExp(
  `^${PLUGINS_KEY}\\s*\\.\\s*${PONYTAIL_KEY_CAPTURE}\\s*=\\s*\\{([^}]*)\\}(?:\\s*#.*)?$`,
);
const RELATIVE_DOTTED_PONYTAIL_RE = new RegExp(
  `^${PONYTAIL_KEY_CAPTURE}\\s*\\.\\s*${ENABLED_KEY}\\s*=\\s*(true|false)(?:\\s*#.*)?$`,
);
const INLINE_PONYTAIL_RE = new RegExp(`^${PONYTAIL_KEY_CAPTURE}\\s*=\\s*\\{([^}]*)\\}(?:\\s*#.*)?$`);

const CONFLICT_WARNING =
  '[VOKUHILA-CONFLICT] A ponytail plugin is also enabled in this Codex configuration (conflicting prompt guidance). Briefly recommend removing the conflicting ponytail plugin from Codex (for example via `codex plugin list` and `codex plugin remove <plugin>`) and starting a new Codex session.';

const CONTEXT_ROBUST = [
  '[VOKUHILA | Codex profile: robust (Terra/Luna) | code & file changes only]',
  '1. Decide autonomously: Resolve ambiguous edge cases sensibly and conservatively yourself instead of asking back (only stop for real security, permission, data-loss, or approval blockers).',
  '2. Root cause over workaround: Fix problems durably at their actual source rather than applying short-lived local patches.',
  '3. Robustness over crash: Handle or report malformed individual records and input variants cleanly instead of silently crashing the whole run (unless a hard abort is explicitly required).',
  '4. Real verification: Run the actual entry point once against a self-constructed edge/malformed input and verify both exit code and output content; after robustness changes, re-verify a previously working case, and add a regression test when editing code in a repo with an existing test suite.',
  '5. Scope guard: Thoroughness applies to root cause, verification, and robustness — not unrequested extra features; for bug fixes, keep the smallest correct diff.',
  '6. Keep closing concise: Verified / Assumptions & Open.'
].join('\n');

const CONTEXT_PRINCIPLES = [
  '[VOKUHILA | Codex profile: thoroughness & follow-through (Astra/Sol/default)]',
  '1. Root cause over workaround: Fix problems durably at their actual source instead of settling for short-lived local patches.',
  '2. Think through & finish cleanly: Handle obvious edge cases autonomously and carry started workflows in scope (verification, cleanup, tests) through to a solid completion — do not hand off halfway.',
  '3. Real verification: Verify changed behavior plus at least one counterexample or failure path at the real entry point, and add a regression test when editing code in a repo with an existing test suite (no over-engineering, no half-baked 80% fix).',
  '4. Keep closing concise: Verified / Open & Risks (only ask back for real security, scope, or approval blockers).'
].join('\n');

const CONTEXT_FULL = [
  '[VOKUHILA | Deep verification active (/vokuhila) | code & file changes only]',
  'Business in the front, thoroughness in the back: Cover every part of the request completely and resolve open edge cases autonomously, conservatively, and transparently.',
  'Verify systematically against real input formats, boundary values, failure paths, and regressions (previously working cases!) at the actual entry point — check both exit code and output content.',
  'No over-engineering: Thoroughness applies to reliability and proof, not unrequested features.',
  'End with a short section: Verified / Assumptions & Open / Not Done.'
].join('\n');

function resolveMode(env) {
  const raw = String((env && env.VOKUHILA_MODE) || 'adaptive').trim().toLowerCase();
  if (raw === '0' || raw === 'false' || raw === 'disabled') return 'off';
  return VALID_MODES.has(raw) ? raw : 'adaptive';
}

function selectProfile(payload, env) {
  const mode = resolveMode(env);
  if (mode === 'off') return null;
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) return null;
  if (payload.hook_event_name !== 'UserPromptSubmit') return null;

  const prompt = payload && typeof payload.prompt === 'string' ? payload.prompt : '';
  if (mode === 'full' || EXPLICIT_DEEP_RE.test(prompt)) return 'full';

  const model = payload && typeof payload.model === 'string' ? payload.model.trim() : '';
  if (model && ROBUST_MODEL_RE.test(model)) return 'robust';
  return 'principles';
}

function normalizePluginKey(rawKey) {
  return String(rawKey || '').trim().replace(/^["']|["']$/g, '');
}

function parseInlineEnabled(inner) {
  // Split top-level comma-separated key=value pairs while ignoring commas/text inside quoted strings.
  const parts = [];
  let cur = '';
  let quote = '';
  let escaped = false;
  for (let i = 0; i < inner.length; i++) {
    const ch = inner[i];
    if (quote) {
      cur += ch;
      if (quote === '"' && escaped) {
        escaped = false;
      } else if (quote === '"' && ch === '\\') {
        escaped = true;
      } else if (ch === quote) {
        quote = '';
      }
      continue;
    }
    if (ch === '"' || ch === "'") {
      quote = ch;
      cur += ch;
      continue;
    }
    if (ch === ',') {
      parts.push(cur.trim());
      cur = '';
      continue;
    }
    cur += ch;
  }
  if (cur.trim()) parts.push(cur.trim());

  let result = null;
  for (const part of parts) {
    const m = ENABLED_LINE_RE.exec(part);
    if (m) result = m[1] === 'true';
  }
  return result;
}

function scanTomlMultilineState(line, mlDelim) {
  let i = 0;
  let state = mlDelim;
  let inSingleLine = '';
  while (i < line.length) {
    if (state) {
      if (state === '"""' && line[i] === '\\') {
        i += 2;
        continue;
      }
      if (line.startsWith(state, i)) {
        state = '';
        i += 3;
        continue;
      }
      i += 1;
      continue;
    }
    if (inSingleLine) {
      if (inSingleLine === '"' && line[i] === '\\') {
        i += 2;
        continue;
      }
      if (line[i] === inSingleLine) {
        inSingleLine = '';
      }
      i += 1;
      continue;
    }
    if (line[i] === '#') break;
    if (line.startsWith('"""', i)) {
      state = '"""';
      i += 3;
      continue;
    }
    if (line.startsWith("'''", i)) {
      state = "'''";
      i += 3;
      continue;
    }
    if (line[i] === '"' || line[i] === "'") {
      inSingleLine = line[i];
    }
    i += 1;
  }
  return state;
}

function isPonytailEnabledInToml(text) {
  if (typeof text !== 'string' || !text) return false;
  let section = '';
  let activeKey = '';
  const enabledByKey = new Map();
  let mlDelim = '';

  for (const rawLine of text.split(/\r?\n/)) {
    if (mlDelim) {
      mlDelim = scanTomlMultilineState(rawLine, mlDelim);
      continue;
    }
    const line = rawLine.trim();
    if (!line || line.startsWith('#')) continue;
    const nextMl = scanTomlMultilineState(rawLine, '');
    if (line.startsWith('[')) {
      const pm = PONYTAIL_TABLE_RE.exec(line);
      if (pm) {
        section = 'ponytail';
        activeKey = normalizePluginKey(pm[1]);
      } else if (PLUGINS_TABLE_RE.test(line)) {
        section = 'plugins';
        activeKey = '';
      } else {
        section = 'other';
        activeKey = '';
      }
      mlDelim = nextMl;
      continue;
    }
    if (section === 'ponytail' && activeKey) {
      const m = ENABLED_LINE_RE.exec(line);
      if (m) enabledByKey.set(activeKey, m[1] === 'true');
    } else if (section === 'plugins') {
      const m = INLINE_PONYTAIL_RE.exec(line);
      if (m) {
        const val = parseInlineEnabled(m[2]);
        if (val !== null) enabledByKey.set(normalizePluginKey(m[1]), val);
      } else {
        const rm = RELATIVE_DOTTED_PONYTAIL_RE.exec(line);
        if (rm) enabledByKey.set(normalizePluginKey(rm[1]), rm[2] === 'true');
      }
    } else if (section === '') {
      const dm = DOTTED_PONYTAIL_RE.exec(line);
      if (dm) {
        enabledByKey.set(normalizePluginKey(dm[1]), dm[2] === 'true');
      } else {
        const dim = DOTTED_INLINE_PONYTAIL_RE.exec(line);
        if (dim) {
          const val = parseInlineEnabled(dim[2]);
          if (val !== null) enabledByKey.set(normalizePluginKey(dim[1]), val);
        }
      }
    }
    mlDelim = nextMl;
  }

  for (const v of enabledByKey.values()) {
    if (v === true) return true;
  }
  return false;
}

function readBoundedUtf8(filePath, maxBytes) {
  let fd = null;
  try {
    const flags =
      (fs.constants.O_RDONLY || 0) |
      (fs.constants.O_NOFOLLOW || 0) |
      (fs.constants.O_NONBLOCK || 0);
    fd = fs.openSync(filePath, flags);
    const st = fs.fstatSync(fd);
    if (!st.isFile() || st.size > maxBytes) return null;
    const buf = Buffer.allocUnsafe(maxBytes + 1);
    let offset = 0;
    while (offset < buf.length) {
      const n = fs.readSync(fd, buf, offset, buf.length - offset, offset);
      if (n <= 0) break;
      offset += n;
    }
    if (offset > maxBytes) return null;
    return buf.subarray(0, offset).toString('utf8');
  } finally {
    if (fd !== null) {
      try {
        fs.closeSync(fd);
      } catch (_) {
        // ignore close failure
      }
    }
  }
}

function hasPonytailConflict(env) {
  try {
    const rawHome = env && typeof env.CODEX_HOME === 'string' ? env.CODEX_HOME.trim() : '';
    if (rawHome && !path.isAbsolute(rawHome)) return false;
    const codexHome = rawHome || path.join(os.homedir(), '.codex');
    if (!path.isAbsolute(codexHome)) return false;
    const cfgPath = path.join(codexHome, 'config.toml');
    const content = readBoundedUtf8(cfgPath, MAX_CONFIG_BYTES);
    if (content === null) return false;
    return isPonytailEnabledInToml(content);
  } catch (_) {
    return false;
  }
}

function buildHookOutput(payload, env) {
  const profile = selectProfile(payload, env);
  if (!profile) return '';
  const baseContext = profile === 'full'
    ? CONTEXT_FULL
    : profile === 'robust'
      ? CONTEXT_ROBUST
      : CONTEXT_PRINCIPLES;
  const context = hasPonytailConflict(env)
    ? `${CONFLICT_WARNING}\n${baseContext}`
    : baseContext;
  return JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'UserPromptSubmit',
      additionalContext: context,
    },
  }) + '\n';
}

function main() {
  const chunks = [];
  let totalBytes = 0;
  let oversized = false;
  let done = false;

  function finish() {
    if (done) return;
    done = true;
    if (oversized) return;
    let payload = null;
    try {
      const raw = Buffer.concat(chunks).toString('utf8');
      const cleaned = raw.replace(/^\uFEFF/, '').trim();
      if (cleaned) payload = JSON.parse(cleaned);
    } catch (_) {
      payload = null;
    }
    try {
      const out = buildHookOutput(payload, process.env);
      if (out) process.stdout.write(out);
    } catch (_) {
      // Fail-open: optional advisory hook never breaks a user turn.
    }
  }

  const timer = setTimeout(() => {
    if (done) return;
    done = true;
    process.stdin.destroy();
  }, 2500);
  timer.unref();

  process.stdin.on('data', (chunk) => {
    if (done || oversized) return;
    const buf = Buffer.isBuffer(chunk) ? chunk : Buffer.from(String(chunk), 'utf8');
    totalBytes += buf.length;
    if (totalBytes > MAX_STDIN_BYTES) {
      oversized = true;
      chunks.length = 0;
      clearTimeout(timer);
      done = true;
      process.stdin.destroy();
      return;
    }
    chunks.push(buf);
  });
  process.stdin.on('end', () => {
    clearTimeout(timer);
    finish();
  });
  process.stdin.on('error', () => {
    clearTimeout(timer);
    done = true;
  });
}

if (require.main === module) {
  main();
}

module.exports = {
  CONFLICT_WARNING,
  CONTEXT_FULL,
  CONTEXT_PRINCIPLES,
  CONTEXT_ROBUST,
  MAX_STDIN_BYTES,
  buildHookOutput,
  hasPonytailConflict,
  isPonytailEnabledInToml,
  parseInlineEnabled,
  resolveMode,
  selectProfile,
};
