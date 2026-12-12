'use strict';
// Shell-neutral, allowlisted fail-open entrypoint for Codex Vokuhila hooks.
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const ALLOWED_SCRIPTS = new Set(['vokuhila-hook.js']);

exports.run = function run(script) {
  if (!ALLOWED_SCRIPTS.has(script)) return;
  const target = path.join(__dirname, script);
  if (!fs.existsSync(target)) return;
  spawnSync(process.execPath, [target], { stdio: 'inherit', windowsHide: true });
};
